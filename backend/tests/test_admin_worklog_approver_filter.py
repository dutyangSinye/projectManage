"""工时台账审批人筛选测试：列表、汇总与 CSV 导出保持同一口径。"""

from datetime import date
import unittest

from fastapi.testclient import TestClient
from sqlalchemy import delete, select

from app.db.models import Department, Project, User, Worklog
from app.db.session import SessionLocal
from app.main import app, seed_data


class AdminWorklogApproverFilterTests(unittest.TestCase):
    def setUp(self) -> None:
        seed_data()
        self.db = SessionLocal()
        self.created_worklog_ids: list[int] = []
        self.created_user_ids: list[int] = []

        dept = self.db.scalar(select(Department).limit(1))
        project = self.db.scalar(select(Project).limit(1))
        submitter = self.db.scalar(select(User).order_by(User.id).limit(1))
        assert dept and project and submitter

        approver_a = User(
            feishu_user_id="test-approver-filter-a",
            open_id="ou-test-approver-filter-a",
            name="审批人甲",
            department_id=dept.id,
            employment_status="ACTIVE",
        )
        approver_b = User(
            feishu_user_id="test-approver-filter-b",
            open_id="ou-test-approver-filter-b",
            name="审批人乙",
            department_id=dept.id,
            employment_status="ACTIVE",
        )
        self.db.add_all([approver_a, approver_b])
        self.db.flush()
        self.approver_a_id = approver_a.id
        self.approver_b_id = approver_b.id
        self.created_user_ids.extend([approver_a.id, approver_b.id])

        wl_a = Worklog(
            user_id=submitter.id,
            user_name_snapshot=submitter.name,
            project_id=project.id,
            project_name_snapshot=project.name,
            stage="开发",
            work_type="RND_PROJECT_WORK",
            work_status="LOCAL",
            fill_date=date(2026, 11, 10),
            start_date=date(2026, 11, 10),
            end_date=date(2026, 11, 10),
            quantity=1.0,
            unit="DAY",
            description="审批人甲专属工时记录",
            status="APPROVED",
            approver_user_id=approver_a.id,
            approver_name_snapshot=approver_a.name,
        )
        wl_b = Worklog(
            user_id=submitter.id,
            user_name_snapshot=submitter.name,
            project_id=project.id,
            project_name_snapshot=project.name,
            stage="测试",
            work_type="RND_PROJECT_WORK",
            work_status="LOCAL",
            fill_date=date(2026, 11, 11),
            start_date=date(2026, 11, 11),
            end_date=date(2026, 11, 11),
            quantity=0.5,
            unit="DAY",
            description="审批人乙专属工时记录",
            status="PENDING_APPROVAL",
            approver_user_id=approver_b.id,
            approver_name_snapshot=approver_b.name,
        )
        self.db.add_all([wl_a, wl_b])
        self.db.flush()
        self.wl_a_id = wl_a.id
        self.wl_b_id = wl_b.id
        self.created_worklog_ids.extend([wl_a.id, wl_b.id])
        self.db.commit()

    def tearDown(self) -> None:
        if self.created_worklog_ids:
            self.db.execute(delete(Worklog).where(Worklog.id.in_(self.created_worklog_ids)))
        if self.created_user_ids:
            self.db.execute(delete(User).where(User.id.in_(self.created_user_ids)))
        self.db.commit()
        self.db.close()

    def test_list_and_export_filter_by_approver_user_id(self) -> None:
        with TestClient(app) as client:
            resp_a = client.get(
                "/api/v1/admin/worklogs",
                params={"approver_user_id": self.approver_a_id},
                headers={"X-Demo-User-Id": "1"},
            )
            self.assertEqual(resp_a.status_code, 200, resp_a.text)
            body_a = resp_a.json()
            self.assertEqual(body_a["total"], 1)
            self.assertEqual([item["id"] for item in body_a["items"]], [self.wl_a_id])
            self.assertEqual(body_a["items"][0]["approver_name_snapshot"], "审批人甲")
            self.assertEqual(body_a["summary"]["quantity"], 1.0)
            self.assertEqual(body_a["summary"]["approved_count"], 1)

            resp_b = client.get(
                "/api/v1/admin/worklogs",
                params={"approver_user_id": self.approver_b_id},
                headers={"X-Demo-User-Id": "1"},
            )
            self.assertEqual(resp_b.status_code, 200, resp_b.text)
            body_b = resp_b.json()
            self.assertEqual(body_b["total"], 1)
            self.assertEqual([item["id"] for item in body_b["items"]], [self.wl_b_id])
            self.assertEqual(body_b["summary"]["pending_count"], 1)

            export_resp = client.get(
                "/api/v1/admin/worklogs/export",
                params={"approver_user_id": self.approver_a_id},
                headers={"X-Demo-User-Id": "1"},
            )
            self.assertEqual(export_resp.status_code, 200, export_resp.text)
            csv_text = export_resp.content.decode("utf-8-sig")
            self.assertIn("审批人甲专属工时记录", csv_text)
            self.assertNotIn("审批人乙专属工时记录", csv_text)


if __name__ == "__main__":
    unittest.main()
