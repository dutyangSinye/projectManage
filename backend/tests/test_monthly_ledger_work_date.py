"""月度台账按实际工作日期（start_date）归集回归测试。"""

from datetime import date
import unittest

from fastapi.testclient import TestClient
from sqlalchemy import delete, select

from app.db.models import Project, User, Worklog
from app.db.session import SessionLocal
from app.main import app, seed_data


class MonthlyLedgerWorkDateTests(unittest.TestCase):
    def setUp(self) -> None:
        seed_data()
        self.db = SessionLocal()
        self.created_worklog_ids: list[int] = []

        project = self.db.scalar(select(Project).where(Project.status != "DELETED").order_by(Project.id).limit(1))
        user = self.db.scalar(select(User).order_by(User.id).limit(1))
        assert project and user
        self.project_id = project.id
        self.user_id = user.id

        # 模拟跨月补填：实际工作日期在 2029-11-28，但填报日期在 2029-12-01。
        wl = Worklog(
            user_id=user.id,
            user_name_snapshot=user.name,
            project_id=project.id,
            project_name_snapshot=project.name,
            stage="开发",
            work_type="RND_PROJECT_WORK",
            work_status="LOCAL",
            fill_date=date(2029, 12, 1),
            start_date=date(2029, 11, 28),
            end_date=date(2029, 11, 28),
            quantity=1.0,
            unit="DAY",
            description="跨月补填按工作日期归集测试",
            status="APPROVED",
            approver_user_id=user.id,
            approver_name_snapshot=user.name,
        )
        self.db.add(wl)
        self.db.flush()
        self.worklog_id = wl.id
        self.created_worklog_ids.append(wl.id)
        self.db.commit()

    def tearDown(self) -> None:
        if self.created_worklog_ids:
            self.db.execute(delete(Worklog).where(Worklog.id.in_(self.created_worklog_ids)))
            self.db.commit()
        self.db.close()

    def test_cross_month_backfill_aggregates_by_work_start_date(self) -> None:
        headers = {"X-Demo-User-Id": "1"}
        with TestClient(app) as client:
            # 1. 汇总列表：应归属 2029-11，不归属 2029-12
            nov_summary = client.get("/api/v1/worklogs/monthly-ledger", params={"month": "2029-11"}, headers=headers)
            self.assertEqual(nov_summary.status_code, 200, nov_summary.text)
            nov_items = [item for item in nov_summary.json()["items"] if item["project_id"] == self.project_id]
            self.assertEqual(len(nov_items), 1)
            self.assertEqual(nov_items[0]["approved_days"], 1.0)
            self.assertEqual(nov_items[0]["total_days"], 1.0)

            dec_summary = client.get("/api/v1/worklogs/monthly-ledger", params={"month": "2029-12"}, headers=headers)
            self.assertEqual(dec_summary.status_code, 200, dec_summary.text)
            self.assertEqual(dec_summary.json()["items"], [])

            # 2. 项目明细：应归属 2029-11，不归属 2029-12
            nov_details = client.get(
                f"/api/v1/worklogs/monthly-ledger/{self.project_id}/details",
                params={"month": "2029-11"},
                headers=headers,
            )
            self.assertEqual(nov_details.status_code, 200, nov_details.text)
            self.assertEqual([item["id"] for item in nov_details.json()["items"]], [self.worklog_id])

            dec_details = client.get(
                f"/api/v1/worklogs/monthly-ledger/{self.project_id}/details",
                params={"month": "2029-12"},
                headers=headers,
            )
            self.assertEqual(dec_details.status_code, 200, dec_details.text)
            self.assertEqual(dec_details.json()["items"], [])

            # 3. 打印汇总：应归属 2029-11，不归属 2029-12
            nov_print = client.get(
                f"/api/v1/worklogs/monthly-ledger/{self.project_id}/print",
                params={"month": "2029-11"},
                headers=headers,
            )
            self.assertEqual(nov_print.status_code, 200, nov_print.text)
            self.assertEqual(nov_print.json()["total_quantity"], 1.0)

            dec_print = client.get(
                f"/api/v1/worklogs/monthly-ledger/{self.project_id}/print",
                params={"month": "2029-12"},
                headers=headers,
            )
            self.assertEqual(dec_print.status_code, 200, dec_print.text)
            self.assertEqual(dec_print.json()["total_quantity"], 0.0)

            # 4. 明细 CSV 导出：应出现在 2029-11，不出现在 2029-12
            nov_export = client.get(
                "/api/v1/worklogs/monthly-ledger/export",
                params={"mode": "details", "month": "2029-11", "project_id": self.project_id},
                headers=headers,
            )
            self.assertEqual(nov_export.status_code, 200, nov_export.text)
            self.assertIn("跨月补填按工作日期归集测试", nov_export.content.decode("utf-8-sig"))

            dec_export = client.get(
                "/api/v1/worklogs/monthly-ledger/export",
                params={"mode": "details", "month": "2029-12", "project_id": self.project_id},
                headers=headers,
            )
            self.assertEqual(dec_export.status_code, 200, dec_export.text)
            self.assertNotIn("跨月补填按工作日期归集测试", dec_export.content.decode("utf-8-sig"))


if __name__ == "__main__":
    unittest.main()
