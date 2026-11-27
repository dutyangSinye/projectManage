"""工程止血加固专项测试：SQLite PRAGMA、幂等迁移、会话密钥校验与飞书 Token 缓存。"""

import os
import unittest
from unittest.mock import patch

from sqlalchemy import event, text

from app.db.session import engine
from app.main import (
    DEFAULT_DEV_SESSION_SECRET,
    resolve_session_middleware_secret,
    upgrade_schema,
)
from app.services.feishu import FeishuAdapter


class HardeningTests(unittest.TestCase):
    def test_sqlite_connection_pragmas_enabled(self) -> None:
        with engine.connect() as conn:
            journal_mode = str(conn.exec_driver_sql("PRAGMA journal_mode").scalar() or "").lower()
            busy_timeout = int(conn.exec_driver_sql("PRAGMA busy_timeout").scalar() or 0)
            synchronous = int(conn.exec_driver_sql("PRAGMA synchronous").scalar() or 0)
        self.assertEqual(journal_mode, "wal")
        self.assertGreaterEqual(busy_timeout, 5000)
        self.assertEqual(synchronous, 1)  # NORMAL = 1

    def test_upgrade_schema_does_not_readd_and_drop_retired_cost_columns(self) -> None:
        # 先保证迁移已执行一次
        upgrade_schema()
        executed_ddl: list[str] = []

        def _capture_sql(_conn, _cursor, statement, _parameters, _context, _executemany):
            upper = statement.strip().upper()
            if upper.startswith("ALTER TABLE"):
                executed_ddl.append(statement)

        event.listen(engine, "before_cursor_execute", _capture_sql)
        try:
            upgrade_schema()
        finally:
            event.remove(engine, "before_cursor_execute", _capture_sql)

        self.assertEqual(
            executed_ddl,
            [],
            f"Second upgrade_schema() should not execute ALTER TABLE DDL, got: {executed_ddl}",
        )

    def test_session_middleware_secret_enforced_in_app_mode(self) -> None:
        with patch.dict(os.environ, {"FEISHU_MODE": "mock", "FEISHU_SESSION_SECRET": ""}, clear=False):
            self.assertEqual(resolve_session_middleware_secret(), DEFAULT_DEV_SESSION_SECRET)

        for bad_secret in ("", "short", DEFAULT_DEV_SESSION_SECRET):
            with patch.dict(os.environ, {"FEISHU_MODE": "app", "FEISHU_SESSION_SECRET": bad_secret}, clear=False):
                with self.assertRaises(RuntimeError):
                    resolve_session_middleware_secret()

        strong_secret = "prod-secret-with-more-than-16-chars"
        with patch.dict(os.environ, {"FEISHU_MODE": "app", "FEISHU_SESSION_SECRET": strong_secret}, clear=False):
            self.assertEqual(resolve_session_middleware_secret(), strong_secret)

    def test_feishu_adapter_caches_tenant_and_app_tokens(self) -> None:
        adapter = FeishuAdapter()
        adapter.app_id = "cli_test_app"
        adapter.app_secret = "secret_1"
        adapter.clear_token_cache()

        calls = {"tenant": 0, "app": 0}

        def fake_json_request(_method, _url, _payload=None, _headers=None):
            calls["tenant"] += 1
            return {"code": 0, "tenant_access_token": f"tenant-tok-{calls['tenant']}", "expire": 7200}

        def fake_auth_request(_method, _url, _payload=None, _headers=None):
            calls["app"] += 1
            return {"code": 0, "app_access_token": f"app-tok-{calls['app']}", "expire": 7200}

        with (
            patch.object(adapter, "_json_request", side_effect=fake_json_request),
            patch.object(adapter, "_auth_request", side_effect=fake_auth_request),
        ):
            self.assertEqual(adapter._tenant_access_token(), "tenant-tok-1")
            self.assertEqual(adapter._tenant_access_token(), "tenant-tok-1")
            self.assertEqual(calls["tenant"], 1)

            self.assertEqual(adapter._app_access_token(), "app-tok-1")
            self.assertEqual(adapter._app_access_token(), "app-tok-1")
            self.assertEqual(calls["app"], 1)

            # 凭证变化后缓存键自动隔离，不会误用旧 token
            adapter.app_secret = "secret_2"
            self.assertEqual(adapter._tenant_access_token(), "tenant-tok-2")
            self.assertEqual(calls["tenant"], 2)


if __name__ == "__main__":
    unittest.main()
