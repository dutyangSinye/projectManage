"""业务配置常量与环境变量帮助函数。

从历史 main.py 中按原样抽取，供拆分后的各领域 Router/Service 复用。
当前阶段 main.py 通过 re-export 保持外部 import 兼容。
"""

import os


def env_bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).lower() in {"1", "true", "yes", "on"}


API_VERSION = "3.0.105"
TIMEZONE_DATA_MIGRATION_VERSION = 1
RBAC_RESET_MARKER = "RBAC_ROLE_RESET_V3_0_24"
FIRST_FEISHU_ADMIN_MARKER = "FIRST_FEISHU_ADMIN_USER_ID"
RBAC_ACTIONS = ("VIEW", "CREATE", "UPDATE", "EDIT", "DELETE", "APPROVE", "EXPORT", "IMPORT", "UPLOAD", "DOWNLOAD", "SYNC", "RETRY", "CONFIGURE", "PUBLISH", "DISABLE", "REVERSE")
RBAC_SCOPE_RANK = {"SELF": 1, "OWNED_PROJECTS": 2, "DEPARTMENT_AND_CHILDREN": 3, "ALL": 4}
RBAC_SCOPE_LABELS = {
    "SELF": "仅本人",
    "OWNED_PROJECTS": "负责项目",
    "DEPARTMENT_AND_CHILDREN": "本部门及下级",
    "ALL": "全部数据",
}
RBAC_MENU_SEED = [
    ("workbench", None, "工作台", "workbench", 10, ["VIEW"]),
    ("worklogs", None, "工时管理", "worklogs", 20, ["VIEW", "CREATE", "EDIT", "DELETE", "EXPORT"]),
    ("approvals", "worklogs", "工时审批", "approvals", 21, ["VIEW", "APPROVE"]),
    ("reports", "worklogs", "工时看板", "reports", 22, ["VIEW", "EXPORT"]),
    ("projects", None, "项目管理", "projects", 30, ["VIEW", "CREATE", "EDIT", "DELETE"]),
    ("project_budget", "projects", "项目预算项", "projectBudgetItems", 31, ["VIEW", "CREATE", "EDIT", "DELETE", "IMPORT", "EXPORT"]),
    ("contracts", None, "项目合同", "projectContracts", 32, ["VIEW", "CREATE", "EDIT", "DELETE"]),
    ("receipts", None, "合同收款", "projectReceipts", 33, ["VIEW", "CREATE", "EDIT", "DELETE", "APPROVE", "EXPORT"]),
    ("payments", None, "合同付款", "projectPayments", 34, ["VIEW", "CREATE", "EDIT", "DELETE", "APPROVE", "EXPORT"]),
    ("receipt_ledger", None, "回款台账", "receiptLedger", 35, ["VIEW", "CREATE", "EDIT", "DELETE", "EXPORT"]),
    ("payment_plan", None, "付款计划", "paymentPlans", 36, ["VIEW", "CREATE", "EDIT", "DELETE", "EXPORT"]),
    ("business_analysis", None, "经营分析", "businessAnalysis", 37, ["VIEW", "EXPORT"]),
    ("project_expenses", None, "项目费用", "projectExpenses", 38, ["VIEW", "CREATE", "EDIT", "DELETE", "APPROVE", "REVERSE", "EXPORT"]),
    ("labor_costs", None, "人工成本结转", "laborCosts", 39, ["VIEW", "CREATE", "EDIT", "DELETE", "APPROVE", "REVERSE", "EXPORT"]),
    ("cost_review", None, "费用复核", "costReview", 40, ["VIEW", "APPROVE"]),
    ("project_board", None, "项目看板", "projectBoard", 41, ["VIEW", "EXPORT"]),
    ("counterparties", None, "客户与供应商", "customers", 42, ["VIEW", "CREATE", "EDIT", "DELETE"]),
    ("cash_approval", None, "收付款复核", "projectReceipts", 43, ["VIEW", "APPROVE"]),
    ("budget_templates", None, "预算项模板", "budgetTemplates", 45, ["VIEW", "CREATE", "EDIT", "DELETE"]),
    ("integrations", None, "集成与通知", "integrations", 50, ["VIEW", "CONFIGURE", "SYNC", "EXPORT"]),
    ("admins", None, "权限管理", "adminPermissions", 51, ["VIEW", "CONFIGURE"]),
    ("approval_positions", None, "复核岗位", "approvalPositions", 52, ["VIEW", "CONFIGURE"]),
    ("configuration", None, "基础配置", "configuration", 54, ["VIEW", "CREATE", "EDIT", "DELETE"]),
]
RETIRED_MENU_SEED = ["budget_templates", "project_budget"]
PURGED_MENU_SEED = ["personnel_costs", "approval_workflows"]
RBAC_ROLE_SEED = {
    "system_admin": ("系统管理员", "拥有全部菜单、操作和数据范围", {code: list(actions) for code, _, _, _, _, actions in RBAC_MENU_SEED}, "ALL"),
    "project_manager": ("项目经营管理员", "维护项目经营主数据、预算、成本和收付款", {code: list(actions) for code, _, _, _, _, actions in RBAC_MENU_SEED if code in {"projects", "project_budget", "contracts", "receipts", "payments", "receipt_ledger", "payment_plan", "business_analysis", "project_expenses", "labor_costs", "cost_review", "project_board", "counterparties"}}, "ALL"),
    "project_owner": ("项目负责人", "管理负责项目的经营数据", {code: ["VIEW", "CREATE", "EDIT"] for code in ["projects", "contracts", "receipts", "payments", "receipt_ledger", "payment_plan", "project_expenses", "labor_costs"]} | {"project_budget": ["VIEW"], "business_analysis": ["VIEW"], "project_board": ["VIEW"], "cost_review": ["VIEW"]}, "OWNED_PROJECTS"),
    "cashier": ("出纳", "处理合同收付款单据和收付款复核", {"receipts": ["VIEW", "CREATE", "EDIT", "APPROVE"], "payments": ["VIEW", "CREATE", "EDIT", "APPROVE"], "cash_approval": ["VIEW", "APPROVE"], "cost_review": ["VIEW"]}, "OWNED_PROJECTS"),
    "worklog_manager": ("工时管理员", "维护工时台账和工时看板", {"worklogs": ["VIEW", "EDIT", "DELETE", "EXPORT"], "reports": ["VIEW", "EXPORT"]}, "DEPARTMENT_AND_CHILDREN"),
    "worklog_approver": ("工时审批人", "处理分配给自己的工时审批", {"approvals": ["VIEW", "APPROVE"]}, "SELF"),
    "cost_reviewer": ("费用复核员", "一级复核合同付款、项目费用和人工成本结转", {"cost_review": ["VIEW", "APPROVE"], "payments": ["VIEW"], "project_expenses": ["VIEW"], "labor_costs": ["VIEW"]}, "ALL"),
    "finance": ("财务", "按月录入人工成本结转并维护项目成本", {"labor_costs": ["VIEW", "CREATE", "EDIT", "DELETE", "REVERSE", "EXPORT"], "project_expenses": ["VIEW", "CREATE", "EDIT", "DELETE", "REVERSE", "EXPORT"], "project_budget": ["VIEW", "EXPORT"], "cost_review": ["VIEW"], "projects": ["VIEW"], "project_board": ["VIEW"]}, "ALL"),
    "business_viewer": ("经营查看者", "只读查看项目经营数据", {code: ["VIEW"] for code in ["projects", "project_budget", "contracts", "receipts", "payments", "project_expenses", "labor_costs", "project_board", "counterparties"]}, "DEPARTMENT_AND_CHILDREN"),
    "integration_manager": ("集成管理员", "维护飞书集成和通知策略", {"integrations": ["VIEW", "CONFIGURE", "SYNC", "EXPORT"]}, "ALL"),
}
CONFIG_CATEGORY_LABELS = {
    "project_stage": "项目阶段", "work_type": "工时类型", "work_status": "工作状态", "project_status": "项目状态",
    "project_category": "项目大类", "project_sub_category": "项目小类",
}
CLASSIFICATION_TREE_CATEGORIES = {"project_category": "project_sub_category"}
DEFAULT_CONFIG_OPTIONS = {
    "project_stage": [("需求", "需求"), ("设计", "设计"), ("开发", "开发"), ("联调", "联调"), ("测试", "测试"), ("交付", "交付"), ("管理", "管理"), ("现场", "现场"), ("其它", "其它")],
    "work_type": [
        ("RND_PROJECT_WORK", "研发项目工时"), ("TECH_SERVICE_WORK", "技术服务工时"), ("DEMO_PROMOTION_WORK", "观摩推广工时"),
        ("MARKETING_WORK", "市场营销工时"), ("MANAGEMENT_WORK", "管理工时"), ("OTHER_WORK", "其他工时"),
    ],
    "work_status": [("LOCAL", "本地"), ("BUSINESS_TRIP", "出差"), ("REMOTE", "异地办公"), ("LEAVE", "休假")],
    "project_status": [("PRE_APPROVAL", "预立项"), ("ACTIVE", "进行中"), ("ACCEPTANCE", "验收中"), ("PAUSED", "已暂停"), ("COMPLETED", "已完成"), ("PRE_APPROVAL_FAILED", "预立项失败")],
}
PROJECT_WORK_TYPES = {"RND_PROJECT_WORK", "TECH_SERVICE_WORK", "PROJECT"}
NON_PROJECT_WORK_TYPES = {"DEMO_PROMOTION_WORK", "MARKETING_WORK", "MANAGEMENT_WORK", "OTHER_WORK", "MANAGEMENT", "OTHER"}
LEGACY_WORK_TYPE_VALUES = {"PROJECT", "MANAGEMENT", "OTHER"}
WORK_TYPE_PROJECT_CATEGORY = {"RND_PROJECT_WORK": "RND_PROJECT", "TECH_SERVICE_WORK": "BUSINESS_PROJECT"}
PRE_APPROVAL_CONVERTIBLE_WORK_TYPES = {"RND_PROJECT_WORK", "TECH_SERVICE_WORK", "PROJECT"}
DEFAULT_CLASSIFICATION_TREES = {
    "project_category": [
        ("BUSINESS_PROJECT", "经营项目", [("ENTRUSTED_RND", "委托研发"), ("EQUIPMENT_SALES", "设备销售"), ("TECHNICAL_SERVICE", "技术服务"), ("ROBOT_CONSTRUCTION", "机器人施工"), ("EQUIPMENT_RENTAL", "设备租赁")]),
        ("RND_PROJECT", "研发项目", [("SELF_DEVELOPED_RND", "自主研发"), ("EXTERNAL_DECLARATION", "外部申报")]),
    ],
}
LEGACY_PROJECT_CATEGORY_ALIASES = {
    "TOPIC_PROJECT": ("RND_PROJECT", None), "SELF_DEVELOPED_RND": ("RND_PROJECT", "SELF_DEVELOPED_RND"),
    "EXTERNAL_DECLARATION": ("RND_PROJECT", "EXTERNAL_DECLARATION"), "IMPLEMENTATION_PROJECT": ("BUSINESS_PROJECT", None),
    "DEMONSTRATION_PROJECT": ("BUSINESS_PROJECT", None), "研发项目": ("RND_PROJECT", None), "课题项目": ("RND_PROJECT", None),
    "实施项目": ("BUSINESS_PROJECT", None), "观摩项目": ("BUSINESS_PROJECT", None), "经营项目": ("BUSINESS_PROJECT", None),
    "自主研发": ("RND_PROJECT", "SELF_DEVELOPED_RND"), "外部申报": ("RND_PROJECT", "EXTERNAL_DECLARATION"),
}
PROJECT_CATEGORY_LABELS = {"BUSINESS_PROJECT": "经营项目", "RND_PROJECT": "研发项目"}
_BUDGET_TEMPLATES = [
    ("LABOR_COST", "人工费用", "LABOR"), ("MATERIAL_EQUIPMENT", "材料、设备采购", "MIXED"),
    ("UTILITIES", "水、电、燃气费用", "MIXED"), ("OUTSOURCING", "委托、分包、外包费用", "MIXED"),
    ("TRAVEL_COST", "差旅费用", "MIXED"), ("PACKAGING_TRANSPORT", "包装、运输费用", "MIXED"),
    ("LEASE_DEPRECIATION", "租赁费、折旧费", "MIXED"), ("OTHER_COST", "其他费用", "MIXED"),
]
DEFAULT_BUDGET_ITEM_TEMPLATES = {
    "BUSINESS_PROJECT": list(_BUDGET_TEMPLATES),
    "RND_PROJECT": list(_BUDGET_TEMPLATES),
}
PROJECT_BUDGET_ITEM_COUNT = len(_BUDGET_TEMPLATES)
LEGACY_BUDGET_ITEM_CODE_MAP = {
    "LABOR_COST": "LABOR_COST", "MATERIAL_COST": "MATERIAL_EQUIPMENT", "EQUIPMENT_PURCHASE": "MATERIAL_EQUIPMENT",
    "TECH_SERVICE": "OUTSOURCING", "ENGINEERING_SUBCONTRACT": "OUTSOURCING", "EXTERNAL_PROCESSING": "OUTSOURCING",
    "DECLARATION_SERVICE": "OUTSOURCING", "LOGISTICS_PACKING": "PACKAGING_TRANSPORT",
    "NO_CONTRACT_INVOICE": "OTHER_COST", "TEST_EXPERIMENT": "OTHER_COST",
}
DEFAULT_NOTIFICATION_POLICIES = [
    ("WORKLOG_APPROVAL", "工时审批提醒", True, 0), ("SETTLEMENT_APPROVED", "合同收付款审批结果", True, 0),
    ("STAGE_UPCOMING", "合同阶段临期", True, 7), ("STAGE_DUE", "合同阶段到期", True, 0), ("STAGE_OVERDUE", "合同阶段逾期", True, 0),
    ("COST_BUDGET_NEAR", "成本预算接近上限", True, 0), ("COST_BUDGET_OVER", "成本预算超支", True, 0),
    ("PENDING_RECEIPT", "待复核合同收款单", True, 0), ("PENDING_PAYMENT_REVIEW", "合同付款待复核", True, 0),
    ("PENDING_EXPENSE_REVIEW", "项目费用待复核", True, 0), ("PENDING_LABOR_REVIEW", "人工成本待复核", True, 0),
    ("COST_REVIEW_RESULT", "费用复核结果", True, 0), ("WORKLOG_FILL_REMINDER", "工时填报提醒", False, 0),
    ("WORKLOG_FILL_REMINDER_T1", "工时补填提醒（T-1）", False, 0),
]
WORKLOG_FILL_REMINDER_TYPE = "WORKLOG_FILL_REMINDER"
WORKLOG_FILL_REMINDER_DEFAULT_TIME = "09:00"
WORKLOG_FILL_REMINDER_MATCH_WINDOW_MINUTES = 10
WORKDAY_WEEKDAYS = (0, 1, 2, 3, 4)
CHINA_2026_WORK_CALENDAR_SOURCE = "国务院办公厅2026年部分节假日安排"
CHINA_2026_HOLIDAYS = {
    "2026-01-01": "元旦", "2026-01-02": "元旦", "2026-01-03": "元旦",
    "2026-02-15": "春节", "2026-02-16": "春节", "2026-02-17": "春节", "2026-02-18": "春节", "2026-02-19": "春节", "2026-02-20": "春节", "2026-02-21": "春节", "2026-02-22": "春节", "2026-02-23": "春节",
    "2026-04-04": "清明节", "2026-04-05": "清明节", "2026-04-06": "清明节",
    "2026-05-01": "劳动节", "2026-05-02": "劳动节", "2026-05-03": "劳动节", "2026-05-04": "劳动节", "2026-05-05": "劳动节",
    "2026-06-19": "端午节", "2026-06-20": "端午节", "2026-06-21": "端午节",
    "2026-09-25": "中秋节", "2026-09-26": "中秋节", "2026-09-27": "中秋节",
    "2026-10-01": "国庆节", "2026-10-02": "国庆节", "2026-10-03": "国庆节", "2026-10-04": "国庆节", "2026-10-05": "国庆节", "2026-10-06": "国庆节", "2026-10-07": "国庆节",
}
CHINA_2026_ADJUSTED_WORKDAYS = {
    "2026-01-04": "元旦调休上班", "2026-02-14": "春节调休上班", "2026-02-28": "春节调休上班",
    "2026-05-09": "劳动节调休上班", "2026-09-20": "中秋节调休上班", "2026-10-10": "国庆节调休上班",
}
WORKLOG_FILL_REMINDER_T1_TYPE = "WORKLOG_FILL_REMINDER_T1"
WORKLOG_FILL_REMINDER_T1_DEFAULT_TIME = "09:30"
RETIRED_NOTIFICATION_TYPES = ["PENDING_PAYMENT", "PAYMENT_RESULT", "EXPENSE_APPROVAL", "EXPENSE_RESULT", "EXPENSE_PAYMENT"]


# === 从 main.py 原样迁入的配置/种子函数 ===
