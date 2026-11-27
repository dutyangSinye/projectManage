"""锁定 OpenAPI 路由契约，防止渐进式拆分过程中漏迁或改变接口路径。"""

import unittest

from app.main import app


def route_signatures() -> set[tuple[str, str]]:
    return {
        (method.upper(), path)
        for path, methods in app.openapi()["paths"].items()
        for method in methods
    }


BASELINE_ROUTE_COUNT = 209

# 仅列出长期稳定的跨模块核心路径，避免把实现细节写死在测试里。
EXPECTED_ROUTE_SIGNATURES = {
    ("GET", "/health"),
    ("GET", "/api/v1/auth/config"),
    ("POST", "/api/v1/auth/feishu/exchange"),
    ("POST", "/api/v1/auth/logout"),
    ("GET", "/api/v1/me"),
    ("GET", "/api/v1/integrations/health"),
    ("GET", "/api/v1/integrations/overview"),
    ("GET", "/api/v1/projects"),
    ("POST", "/api/v1/projects"),
    ("GET", "/api/v1/projects/{project_id}"),
    ("PATCH", "/api/v1/projects/{project_id}"),
    ("DELETE", "/api/v1/projects/{project_id}"),
    ("GET", "/api/v1/worklogs"),
    ("POST", "/api/v1/worklogs"),
    ("GET", "/api/v1/worklogs/{worklog_id}"),
    ("PATCH", "/api/v1/worklogs/{worklog_id}"),
    ("DELETE", "/api/v1/worklogs/{worklog_id}"),
    ("GET", "/api/v1/approvals/pending"),
    ("GET", "/api/v1/approvals/processed"),
    ("POST", "/api/v1/approvals/{task_id}/approve"),
    ("POST", "/api/v1/approvals/{task_id}/reject"),
    ("GET", "/api/v1/contracts"),
    ("POST", "/api/v1/contracts"),
    ("GET", "/api/v1/contracts/{contract_id}"),
    ("PATCH", "/api/v1/contracts/{contract_id}"),
    ("DELETE", "/api/v1/contracts/{contract_id}"),
    ("GET", "/api/v1/receipts"),
    ("POST", "/api/v1/receipts"),
    ("GET", "/api/v1/payments"),
    ("POST", "/api/v1/payments"),
    ("GET", "/api/v1/customers"),
    ("POST", "/api/v1/customers"),
    ("GET", "/api/v1/suppliers"),
    ("POST", "/api/v1/suppliers"),
    ("GET", "/api/v1/project-cost-entries"),
    ("POST", "/api/v1/project-cost-entries"),
    ("GET", "/api/v1/cost-review"),
    ("GET", "/api/v1/receipt-ledger"),
    ("GET", "/api/v1/payment-plans"),
    ("GET", "/api/v1/business-analysis"),
    ("GET", "/api/v1/reports/workload"),
}


class OpenApiContractTests(unittest.TestCase):
    def test_total_route_count_is_stable(self) -> None:
        signatures = route_signatures()
        # 当前基线共 209 个路由；拆分只允许新增，不允许减少。
        self.assertGreaterEqual(len(signatures), BASELINE_ROUTE_COUNT, f"route count dropped to {len(signatures)}")

    def test_core_route_signatures_are_preserved(self) -> None:
        missing = EXPECTED_ROUTE_SIGNATURES - route_signatures()
        self.assertEqual(missing, set(), f"missing core routes: {sorted(missing)}")


if __name__ == "__main__":
    unittest.main()
