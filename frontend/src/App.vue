<script setup lang="ts">
import {
  computed,
  nextTick,
  onBeforeUnmount,
  onMounted,
  reactive,
  ref,
  watch,
} from "vue";
import { BarChart, LineChart, PieChart } from "echarts/charts";
import {
  GridComponent,
  LegendComponent,
  TooltipComponent,
} from "echarts/components";
import { init, use, type ECharts, type EChartsOption } from "echarts/core";
import { CanvasRenderer } from "echarts/renderers";

const APPLICATION_TIME_ZONE = "Asia/Shanghai";
const dateTimeParts = new Intl.DateTimeFormat("en-US", {
  timeZone: APPLICATION_TIME_ZONE,
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23",
  hour12: false,
});
const dateParts = new Intl.DateTimeFormat("en-US", {
  timeZone: APPLICATION_TIME_ZONE,
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
});

const formatApplicationParts = (
  formatter: Intl.DateTimeFormat,
  value: Date = new Date(),
) => Object.fromEntries(formatter.formatToParts(value).map(({ type, value: part }) => [type, part]));

const applicationDate = (value: Date = new Date()) => {
  const parts = formatApplicationParts(dateParts, value);
  return `${parts.year}-${parts.month}-${parts.day}`;
};

const applicationTime = (value: Date = new Date()) => {
  const parts = formatApplicationParts(dateTimeParts, value);
  return `${parts.hour}:${parts.minute}`;
};

const parseApplicationDateTime = (value: string) => {
  const normalized = value.trim().replace(" ", "T");
  if (!/[zZ]|[+-]\d{2}:?\d{2}$/.test(normalized)) {
    return new Date(`${normalized}+08:00`);
  }
  return new Date(normalized);
};

use([
  BarChart,
  LineChart,
  PieChart,
  GridComponent,
  LegendComponent,
  TooltipComponent,
  CanvasRenderer,
]);

type Page =
  | "workbench"
  | "worklogs"
  | "editor"
  | "detail"
  | "approvals"
  | "approvalDetail"
  | "receiptDetail"
  | "paymentDetail"
  | "reports"
  | "projects"
  | "projectDetail"
  | "projectContracts"
  | "contractDetail"
  | "projectReceipts"
  | "projectPayments"
  | "receiptLedger"
  | "paymentPlans"
  | "businessAnalysis"
  | "expenseContractAnalysis"
  | "projectExpenses"
  | "laborCosts"
  | "expenseDetail"
  | "costReview"
  | "projectBoard"
  | "suppliers"
  | "customers"
  | "integrations"
  | "monthlyWorklogLedger"
  | "adminWorklogs"
  | "adminPermissions"
  | "approvalPositions"
  | "configuration";
type ManagementPermission =
  | "projects"
  | "contracts"
  | "receipts"
  | "payments"
  | "receipt_ledger"
  | "payment_plan"
  | "business_analysis"
  | "project_expenses"
  | "labor_costs"
  | "cost_review"
  | "project_board"
  | "counterparties"
  | "cash_approval"
  | "worklogs"
  | "budget_templates"
  | "integrations"
  | "admins"
  | "approval_positions"
  | "configuration";
type AdminPermissionField =
  | "can_manage_projects"
  | "can_manage_contracts"
  | "can_manage_receipts"
  | "can_manage_payments"
  | "can_view_project_board"
  | "can_manage_counterparties"
  | "can_approve_cash"
  | "can_manage_worklogs"
  | "can_manage_integrations"
  | "can_manage_admins"
  | "can_manage_configuration";
type DemoUser = {
  id: number;
  name: string;
  email?: string | null;
  department_name: string;
  department_id?: number | null;
  department_path?: string;
  roles?: string[];
  management_permissions?: ManagementPermission[];
  permission_menus?: EffectivePermissionMenu[];
  data_scopes?: Record<string, string>;
  is_system_admin?: boolean;
};
type OrgDepartment = {
  id: number;
  feishu_department_id: string;
  name: string;
  parent_name: string | null;
  parent_id?: number | null;
  path?: string;
  is_active: boolean;
};
type OrgDepartmentNode = {
  department: OrgDepartment;
  depth: number;
  hasChildren: boolean;
};
type Customer = {
  id: number;
  code: string;
  name: string;
  short_name: string | null;
  unified_credit_code?: string | null;
  contact_name?: string | null;
  contact_phone?: string | null;
  contact_email?: string | null;
  address?: string | null;
  office_address?: string | null;
  license_expiry_date?: string | null;
  bank_name?: string | null;
  bank_branch?: string | null;
  bank_account?: string | null;
  invoice_title?: string | null;
  taxpayer_id?: string | null;
  invoice_address?: string | null;
  invoice_phone?: string | null;
  notes?: string | null;
  status: string;
};
type Supplier = Customer;
type ProjectContract = {
  id: number;
  contract_no: string;
  name: string;
  project_id: number;
  project_name: string;
  contract_type: "INCOME" | "EXPENSE";
  counterparty_type: "CUSTOMER" | "SUPPLIER";
  counterparty_id: number;
  counterparty_name: string;
  amount: number;
  amount_without_tax?: number;
  tax_rate?: number;
  tax_amount?: number;
  budget_item_id?: number | null;
  budget_item_name?: string | null;
  sign_date: string | null;
  start_date: string | null;
  end_date: string | null;
  status: string;
  description: string | null;
  stage_count: number;
  settled_amount: number;
  remaining_amount?: number;
  settlement_rate?: number | null;
  settled_document_count?: number;
  next_stage_name?: string | null;
  next_stage_date?: string | null;
};
type DocumentAttachment = {
  id: number;
  document_type?: "RECEIPT" | "PAYMENT";
  document_id?: number;
  contract_id?: number;
  file_name: string;
  mime_type: string;
  file_size: number;
  uploaded_by: number;
  uploaded_by_name: string;
  created_at: string;
  can_preview: boolean;
  preview_kind: "word" | "excel" | "powerpoint" | "pdf" | "image" | "download";
};
type ContractAttachment = DocumentAttachment & { contract_id: number };
type ProjectContractStage = {
  id: number;
  contract_id: number;
  name: string;
  amount: number;
  amount_without_tax?: number;
  tax_rate?: number;
  tax_amount?: number;
  planned_date: string | null;
  payment_applied_at?: string | null;
  latest_approval_completed_at?: string | null;
  remind_days_before?: number;
  reminder_paused?: boolean;
  sort_order: number;
  status: string;
  settled_amount?: number;
  remaining_amount?: number;
  settlement_rate?: number | null;
  settled_document_count?: number;
};
type ExpenseContractAnalysis = {
  summary: { contract_count: number; supplier_count: number; contract_amount: number; company_contract_amount: number; supplier_share: number | null; stage_amount: number; paid_amount: number; pending_amount: number; remaining_amount: number; payment_rate: number | null; stage_count: number; missing_planned_date_count: number; overpaid_stage_count: number; mismatched_contract_count: number; pending_payment_count: number; overdue_amount: number | null; upcoming_amount: number | null };
  suppliers: { id: number; name: string; contract_count: number; contract_amount: number; paid_amount: number; pending_amount: number }[];
  contracts: { id: number; name: string; contract_no: string; supplier_id: number; supplier_name: string; project_id: number; project_name: string; amount: number; paid_amount: number; pending_amount: number; remaining_amount: number; stage_amount: number }[];
  stages: { id: number; contract_id: number; contract_name: string; supplier_name: string; project_name: string; name: string; amount: number; paid_amount: number; pending_amount: number; remaining_amount: number; planned_date: string | null; payment_applied_at: string | null; latest_approval_completed_at: string | null; payment_count: number; status: string }[];
  trend: { month: string; applied_amount: number; paid_amount: number }[];
  approval_efficiency: { completed_count: number; median_hours: number | null; p90_hours: number | null };
};
type Receipt = {
  id: number;
  receipt_no: string;
  project_id: number;
  project_name: string;
  contract_id: number;
  contract_name: string;
  contract_no?: string | null;
  counterparty_name?: string | null;
  stage_id: number | null;
  stage_name: string | null;
  amount: number;
  amount_without_tax: number;
  tax_rate: number;
  tax_amount: number;
  receipt_date: string;
  payer_name: string;
  payer_bank_name: string | null;
  payer_bank_account: string | null;
  status: string;
  submitted_at: string | null;
  approved_at: string | null;
  comment: string | null;
  submitted_by_name?: string | null;
  approved_by_name?: string | null;
  stage_planned_amount?: number | null;
  stage_settled_amount?: number | null;
  stage_remaining_amount?: number | null;
  stage_settlement_rate?: number | null;
  approval_timeline?: ApprovalTimelineEvent[];
  can_withdraw?: boolean;
};
type Payment = {
  id: number;
  payment_no: string;
  project_id: number;
  project_name: string;
  contract_id: number;
  contract_name: string;
  contract_no?: string | null;
  counterparty_name?: string | null;
  stage_id: number | null;
  stage_name: string | null;
  amount: number;
  amount_without_tax: number;
  tax_rate: number;
  tax_amount: number;
  payment_date: string;
  payee_name: string;
  payee_bank_name: string | null;
  payee_bank_account: string | null;
  budget_item_id?: number | null;
  budget_item_name?: string | null;
  status: string;
  submitted_at: string | null;
  approved_at: string | null;
  comment: string | null;
  submitted_by_name?: string | null;
  approved_by_name?: string | null;
  stage_planned_amount?: number | null;
  stage_settled_amount?: number | null;
  stage_remaining_amount?: number | null;
  stage_settlement_rate?: number | null;
  approval_timeline?: ApprovalTimelineEvent[];
  current_workflow_instance_id?: number | null;
  current_node_name?: string | null;
  current_task_id?: number | null;
  version?: number;
  approval_path?: WorkflowPathNode[];
  can_approve?: boolean;
  can_withdraw?: boolean;
};
type ReceiptLedgerRow = {
  id: number | null;
  period_month: string;
  project_id: number;
  project_name: string;
  project_code?: string | null;
  owner_name?: string | null;
  department_name?: string | null;
  contract_id: number;
  contract_name: string;
  contract_no?: string | null;
  customer_name?: string | null;
  contract_amount: number;
  receivable_amount: number;
  received_amount: number;
  unreceived_amount: number;
  previous_plan_amount: number;
  previous_actual_amount: number;
  current_plan_amount: number;
  current_actual_amount: number;
  completion_rate: number | null;
  progress_note?: string | null;
  expected_finish_date?: string | null;
  remark?: string | null;
  updated_by_name?: string | null;
  updated_at?: string | null;
  warning_tags: string[];
};
type ReceiptLedgerSummary = {
  contract_amount: number;
  receivable_amount: number;
  received_amount: number;
  unreceived_amount: number;
  current_plan_amount: number;
  current_actual_amount: number;
  completion_rate: number | null;
  overdue_unreceived_amount: number;
};
type ReceiptLedgerList = {
  items: ReceiptLedgerRow[];
  summary: ReceiptLedgerSummary;
};
type PaymentPlan = {
  id: number;
  plan_no: string;
  period_month: string;
  department_id?: number | null;
  department_name?: string | null;
  handler_user_id?: number | null;
  handler_name?: string | null;
  payment_category: string;
  source_type: "CONTRACT_STAGE" | "PROJECT_EXPENSE" | "MANUAL";
  source_label: string;
  project_id?: number | null;
  project_name?: string | null;
  contract_id?: number | null;
  contract_name?: string | null;
  contract_stage_id?: number | null;
  contract_stage_name?: string | null;
  payee_type: "SUPPLIER" | "COMPANY" | "EMPLOYEE" | "EXTERNAL_PERSON" | "OTHER";
  payee_type_label: string;
  payee_ref_id?: number | null;
  payee_name_snapshot: string;
  payee_bank_snapshot?: string | null;
  payee_account_last4?: string | null;
  planned_amount: number;
  payment_method: string;
  planned_pay_date?: string | null;
  purpose: string;
  has_finance_material: boolean;
  is_urgent: boolean;
  status: "DRAFT" | "SUBMITTED" | "CONVERTED" | "CANCELLED";
  status_label: string;
  remark?: string | null;
  created_by_name?: string | null;
  created_at: string;
  updated_at: string;
};
type PaymentPlanSummary = {
  planned_amount: number;
  current_month_amount: number;
  urgent_amount: number;
  contract_stage_amount: number;
  project_expense_amount: number;
  personal_payee_amount: number;
  converted_amount: number;
};
type PaymentPlanList = {
  items: PaymentPlan[];
  summary: PaymentPlanSummary;
};
type BusinessAnalysis = {
  period_month: string;
  receipt_summary: ReceiptLedgerSummary;
  payment_summary: PaymentPlanSummary;
  net_cash_flow: number;
  trend: Array<{
    period_month: string;
    receipt_plan_amount: number;
    actual_receipt_amount: number;
    payment_plan_amount: number;
    net_cash_flow: number;
  }>;
  risk_projects: ReceiptLedgerRow[];
  urgent_payments: PaymentPlan[];
};
type ApprovalTimelineEvent = {
  event: string;
  actor_name: string;
  status: string | null;
  comment: string | null;
  occurred_at: string;
};
type ProjectBoardRow = {
  id: number;
  code: string;
  name: string;
  project_type: string;
  project_sub_category: string | null;
  project_category_label: string | null;
  project_sub_category_label: string | null;
  status: string;
  owner_name: string;
  department_path: string;
  customer_name: string | null;
  budget_days: number;
  actual_days: number;
  completion_rate: number | null;
  budget_cost: number;
  actual_cost: number;
  actual_contract_cost: number;
  actual_expense_cost: number;
  personnel_cost: number;
  remaining_cost: number;
  cost_usage_rate: number | null;
  personnel_cost_usage_rate: number | null;
  expense_budget: number;
  expense_budget_remaining: number;
  expense_budget_usage_rate: number | null;
  execution_status: string;
  cost_execution_status: string;
  contract_income: number;
  contract_expense: number;
  received: number;
  paid: number;
  receivable: number;
  payable: number;
  gross_profit: number;
  warning: string | null;
};
type ProjectBoardOption = {
  id: number;
  code: string;
  name: string;
  owner_user_id: number | null;
};
type ProjectBoardInsights = {
  as_of: string;
  trend: Array<{ month: string; received: number; paid: number }>;
  receivable_aging: ProjectBoardAgingBucket[];
  payable_aging: ProjectBoardAgingBucket[];
  warning_items: Array<{ level: string; title: string; detail: string; source_type: string | null; source_id: number | null; project_id: number | null }>;
};
type ProjectBoardAgingBucket = {
  name: string;
  amount: number;
  items: Array<{
    project_id: number;
    project_name: string;
    contract_id: number;
    contract_name: string;
    stage_id: number;
    stage_name: string;
    amount: number;
  }>;
};
type ProjectFinance = {
  project_id: number;
  contract_income: number;
  contract_expense: number;
  received: number;
  paid: number;
  receivable: number;
  payable: number;
  gross_profit: number;
};
type ProjectAnalysisStage = {
  id: number;
  name: string;
  planned_date: string | null;
  planned_amount: number;
  settled_amount: number;
  remaining_amount: number;
  settlement_rate: number | null;
  status: string;
  warning_level: string | null;
  warning_type: string | null;
  days_to_due: number | null;
  settled_document_count: number;
};
type ProjectAnalysisContract = {
  id: number;
  contract_no: string;
  name: string;
  contract_type: "INCOME" | "EXPENSE";
  counterparty_name: string;
  amount: number;
  settled_amount: number;
  remaining_amount: number;
  settlement_rate: number | null;
  stages: ProjectAnalysisStage[];
};
type ProjectAnalysis = {
  project: Project;
  as_of: string;
  kpis: ProjectFinance;
  cost: {
    personnel_cost: number;
    contract_cost: number;
    expense_cost: number;
    total_cost: number;
    budget_cost: number;
    expense_budget: number;
    expense_budget_remaining: number;
    expense_budget_usage_rate: number | null;
    remaining_cost: number;
    personnel_cost_budget_base: number | null;
    personnel_cost_usage_rate: number | null;
    cost_usage_rate: number | null;
    budget_items: ProjectBudgetItem[];
    monthly_trend: Array<{
      month: string;
      personnel_cost: number;
      contract_cost: number;
      expense_cost: number;
      total_cost: number;
    }>;
  };
  settlement: {
    income_contracts: ProjectAnalysisContract[];
    expense_contracts: ProjectAnalysisContract[];
    pending_approval_receipt_amount: number;
    pending_approval_payment_amount: number;
  };
  closeout: {
    planned_end_date: string | null;
    days_to_close: number | null;
    before_close_receivable: number;
    before_close_payable: number;
    after_close_receivable: number;
    after_close_payable: number;
    unscheduled_receivable: number;
    unscheduled_payable: number;
    status: string;
  };
  warnings: Array<{
    level: string;
    warning_type: string;
    title: string;
    detail: string;
    amount: number;
    planned_date: string | null;
    source_type: string | null;
    source_id: number | null;
  }>;
};
type ProjectBudgetItem = {
  id: number;
  project_id: number;
  template_id: number | null;
  code: string;
  name: string;
  source_kind: "LABOR" | "CONTRACT_PAYMENT" | "PROJECT_EXPENSE" | "MIXED";
  sort_order: number;
  budget_amount: number;
  actual_amount: number;
  remaining_amount: number;
  usage_rate: number | null;
  is_active: boolean;
  remark: string | null;
};
type ProjectMember = {
  id: number;
  project_id: number;
  user_id: number;
  user_name: string;
  email: string | null;
  department_id: number | null;
  department_name: string;
  department_path: string;
  member_role: "OWNER" | "MEMBER";
  status: "ACTIVE" | "INACTIVE";
  joined_at: string;
  left_at: string | null;
};
type ProjectWorkdayBudget = {
  project_id: number;
  budget_days: number;
  occupied_days: number;
  actual_days: number;
  remaining_days: number;
  usage_rate: number | null;
  status: "NOT_CONFIGURED" | "NORMAL" | "NEAR_BUDGET" | "OVER_BUDGET";
};
type WorklogProjectOption = ProjectWorkdayBudget & {
  project_name: string;
  project_code: string;
  project_type: string;
};
type WorkbenchProjectRow = {
  id: number;
  code: string;
  name: string;
  project_type: string;
  project_sub_category: string | null;
  project_category_label: string | null;
  project_sub_category_label: string | null;
  status: string;
  owner_name: string;
  department_path: string;
  budget_days: number;
  actual_days: number;
  completion_rate: number | null;
  budget_cost: number;
  expense_budget: number;
  personnel_cost: number;
  cost_usage_rate: number | null;
  execution_status: string;
  contract_income: number;
  contract_expense: number;
  received: number;
  paid: number;
  receivable: number;
  payable: number;
  gross_profit: number;
  warning: string | null;
};
type WorkbenchReminder = {
  kind: string;
  project_id: number;
  project_name: string;
  contract_name: string;
  stage_name: string;
  amount: number;
  remaining: number;
  planned_date: string | null;
};
type WorkbenchOverview = {
  owned_projects: WorkbenchProjectRow[];
  metrics: Record<string, number>;
  reminders: WorkbenchReminder[];
};
type AuditEntry = {
  id: number;
  object_type: string;
  object_id: number;
  action: string;
  actor_name: string;
  old_status: string | null;
  new_status: string | null;
  comment: string | null;
  object_label?: string | null;
  description?: string | null;
  created_at: string;
};
type Project = {
  id: number;
  code: string;
  name: string;
  project_type: string;
  project_sub_category: string | null;
  project_category_label: string | null;
  project_sub_category_label: string | null;
  owner_name: string;
  owner_user_id: number | null;
  approver_name: string | null;
  approver_user_id: number | null;
  leader_name: string | null;
  leader_user_id: number | null;
  department_id: number | null;
  department_name: string | null;
  department_path: string;
  customer_id: number | null;
  customer_name: string | null;
  start_date: string | null;
  planned_end_date: string | null;
  description: string | null;
  budget_days: number;
  budget_cost: number;
  actual_days: number;
  completion_rate: number | null;
  remaining_days: number;
  actual_cost: number;
  personnel_cost: number;
  actual_contract_cost: number;
  actual_expense_cost: number;
  remaining_cost: number;
  personnel_cost_usage_rate: number | null;
  cost_usage_rate: number | null;
  cost_execution_status: string;
  expense_budget_remaining: number;
  expense_budget_usage_rate: number | null;
  execution_status: string;
  project_member_count: number;
  status: string;
  allow_worklog: boolean;
};
type ProjectList = {
  items: Project[];
  total: number;
  page: number;
  page_size: number;
  page_count: number;
};
type ExpenseAttachment = DocumentAttachment & { expense_id: number };
type WorkflowPathNode = {
  sequence: number;
  node_code: string;
  node_name: string;
  approval_mode: string;
  is_payment: boolean;
  assignees: Array<{ id: number; name: string }>;
  status: string;
};
type ExpenseApprovalLog = {
  id: number;
  action: string;
  actor_name: string;
  from_status: string | null;
  to_status: string | null;
  comment: string | null;
  created_at: string;
};
type ProjectExpense = {
  id: number;
  expense_no: string;
  expense_type: "TRAVEL" | "INVOICE" | "OTHER" | "PROJECT_COST" | "LABOR_COST";
  project_id: number;
  project_name: string;
  project_code: string;
  applicant_user_id: number;
  applicant_name: string;
  applicant_department_name: string | null;
  occurred_on: string;
  amount: number;
  amount_without_tax: number;
  tax_rate: number;
  tax_amount: number;
  cost_amount: number;
  budget_item_id?: number | null;
  budget_item_name?: string | null;
  requires_payment: boolean;
  payee_name: string | null;
  payee_bank_name: string | null;
  payee_bank_account: string | null;
  payment_due_date: string | null;
  purpose: string;
  notes: string | null;
  detail: Record<string, string | number | boolean | null>;
  invoice_code: string | null;
  invoice_no: string | null;
  supplier_id: number | null;
  status: string;
  current_node_name: string | null;
  current_task_id: number | null;
  version: number;
  submitted_at: string | null;
  approved_at: string | null;
  paid_at: string | null;
  created_at: string;
  updated_at: string;
  attachment_count: number;
  attachments: ExpenseAttachment[];
  approval_path: WorkflowPathNode[];
  approval_logs: ExpenseApprovalLog[];
  expense_budget: number;
  expense_budget_used: number;
  expense_budget_remaining: number;
  expense_budget_usage_rate: number | null;
  can_edit: boolean;
  can_approve: boolean;
};
type ProjectExpenseList = {
  items: ProjectExpense[];
  total: number;
  page: number;
  page_size: number;
  page_count: number;
  summary: Record<string, number>;
};
type ProjectCostEntry = {
  id: number;
  cost_no: string;
  entry_kind: string;
  project_id: number;
  project_name: string;
  project_code: string;
  applicant_user_id: number | null;
  applicant_name: string;
  applicant_department_name: string | null;
  budget_item_id: number | null;
  budget_item_name: string | null;
  amount: number;
  amount_without_tax: number;
  tax_rate: number;
  tax_amount: number;
  occurred_on: string | null;
  accounting_month: string | null;
  fill_date: string | null;
  description: string | null;
  status: string;
  version: number;
  submitted_by_name: string | null;
  submitted_at: string | null;
  reviewed_by_name: string | null;
  reviewed_at: string | null;
  review_comment: string | null;
  created_at: string | null;
  attachments: DocumentAttachment[];
  can_edit: boolean;
  can_review: boolean;
  can_reverse: boolean;
  can_withdraw: boolean;
  same_month_count: number;
};
type ProjectCostEntryList = {
  items: ProjectCostEntry[];
  total: number;
  page: number;
  page_size: number;
  page_count: number;
  summary: Record<string, number>;
};
type CostReviewItem = {
  kind: string;
  entry_id: number;
  document_no: string;
  document_label: string;
  project_id: number;
  project_name: string;
  project_code: string;
  budget_item_name: string | null;
  amount: number;
  occurred_on: string | null;
  accounting_month: string | null;
  applicant_name: string;
  status: string;
  submitted_at: string | null;
  reviewed_by_name: string | null;
  reviewed_at: string | null;
  review_comment: string | null;
  description: string | null;
};
type CostReviewList = {
  tab: string;
  items: CostReviewItem[];
  total: number;
  page: number;
  page_size: number;
  page_count: number;
  pending_count: number;
  processed_count: number;
};
type WorkflowTask = {
  id: number;
  workflow_instance_id: number;
  document_type: string;
  document_id: number;
  document_no: string;
  project_name: string;
  applicant_name: string;
  amount: number;
  node_sequence: number;
  node_name: string;
  approval_mode: string;
  assignee_user_id: number;
  assignee_name: string;
  status: string;
  comment: string | null;
  processed_at: string | null;
  created_at: string;
};
type ApprovalPosition = {
  id: number;
  code: string;
  name: string;
  description: string | null;
  status: string;
  member_ids: number[];
  member_names: string[];
  updated_at: string;
};
type ImportResource = "customers" | "suppliers" | "contracts" | "labor_costs";
type ImportIssue = {
  row: number;
  field: string;
  message: string;
};
type ImportPreview = {
  resource: ImportResource;
  filename: string;
  total_rows: number;
  valid_rows: number;
  errors: ImportIssue[];
  preview: Array<Record<string, string | number>>;
};
const importColumns: Record<ImportResource, string[]> = {
  customers: ["客户名称", "付款银行", "付款账号"],
  suppliers: ["供应商名称", "收款银行", "收款账号"],
  contracts: ["合同编号", "合同名称", "项目名称", "合同类型", "往来单位名称", "合同含税金额"],
  labor_costs: ["项目名称", "结转月份", "金额", "备注"],
};
type Worklog = {
  id: number;
  project_id: number | null;
  user_name_snapshot?: string;
  project_name_snapshot: string;
  stage: string;
  work_type: string;
  work_status: string;
  fill_date: string;
  start_date: string;
  end_date: string;
  quantity: number;
  unit: string;
  description: string;
  status: string;
  timesheet_id: number | null;
  approver_user_id: number | null;
  approver_name_snapshot: string | null;
  submitted_at: string | null;
  approved_at: string | null;
  rejection_reason: string | null;
  approval_comment: string | null;
  approval_version: number;
  approval_flow_type?: string | null;
  converted_from_project_id?: number | null;
  converted_from_project_name?: string | null;
  converted_at?: string | null;
  converted_by?: number | null;
  conversion_reason?: string | null;
  last_notified_at: string | null;
  updated_at: string;
};
type WorkCalendarDay = {
  calendar_date: string;
  day_type: "WORKDAY" | "HOLIDAY";
  name: string;
  source: string | null;
  is_builtin: boolean;
};
type AdminWorklog = Worklog & {
  serial_no: string | null;
  user_name_snapshot: string;
  user_department_name: string;
  project_department_name: string;
};
type AdminWorklogList = {
  items: AdminWorklog[];
  total: number;
  page: number;
  page_size: number;
  page_count: number;
  summary: Record<string, number>;
  department_options: string[];
};
type OrgApprovalDepartment = {
  id: number;
  name: string;
  path: string;
  manager_user_id: number | null;
  manager_name: string | null;
  is_active: boolean;
};
type OrgApprovalUser = {
  id: number;
  name: string;
  department_id: number | null;
  department_path: string;
  supervisor_user_id: number | null;
  supervisor_name: string | null;
};
type OrgApprovalConfig = {
  departments: OrgApprovalDepartment[];
  users: OrgApprovalUser[];
  market_department_id: number | null;
};
type WorklogMonthlyLedgerItem = {
  project_id: number;
  project_code: string;
  project_name: string;
  project_type: string;
  project_type_name: string;
  project_status: string;
  project_status_name: string;
  department_id: number | null;
  department_name: string;
  owner_user_id: number | null;
  owner_name: string;
  user_count: number;
  approved_days: number;
  pending_days: number;
  rejected_days: number;
  total_days: number;
};
type WorklogMonthlyLedgerList = {
  month: string;
  total_projects: number;
  total_days: number;
  approved_days: number;
  pending_days: number;
  rejected_days: number;
  items: WorklogMonthlyLedgerItem[];
  department_options: string[];
};
type WorklogMonthlyLedgerDetails = {
  month: string;
  project_id: number;
  project_name: string;
  items: AdminWorklog[];
  summary: Record<string, number>;
};
type WorklogMonthlyLedgerPrintRow = {
  index: number;
  user_id: number;
  user_name: string;
  quantity: number;
};
type WorklogMonthlyLedgerPrintView = {
  month: string;
  project_id: number;
  project_name: string;
  project_owner_name: string;
  printed_by_name: string;
  printed_at: string;
  rows: WorklogMonthlyLedgerPrintRow[];
  total_quantity: number;
};
type AdminPermission = {
  id: number | null;
  user_id: number;
  user_name: string;
  department_name: string;
  can_manage_projects: boolean;
  can_manage_contracts: boolean;
  can_manage_receipts: boolean;
  can_manage_payments: boolean;
  can_view_project_board: boolean;
  can_manage_counterparties: boolean;
  can_approve_cash: boolean;
  can_manage_worklogs: boolean;
  can_manage_integrations: boolean;
  can_manage_admins: boolean;
  can_manage_configuration: boolean;
  project_data_scope: "OWNED" | "DEPARTMENT" | "ALL";
  scope_department_id: number | null;
  is_active: boolean;
  is_system_admin: boolean;
};
type ConfigOption = {
  id: number;
  category: string;
  value: string;
  label: string;
  parent_id: number | null;
  level: number;
  path: string | null;
  is_leaf: boolean;
  sort_order: number;
  is_active: boolean;
  is_builtin: boolean;
};
type ClassificationNode = {
  id: number;
  value: string;
  label: string;
  parent_id: number | null;
  level: number;
  path: string | null;
  is_leaf: boolean;
  is_active: boolean;
  is_builtin: boolean;
  sort_order: number;
  children: ClassificationNode[];
};
type ClassificationCatalog = {
  project_category: ClassificationNode[];
};
type ConfigCatalog = { options: Record<string, ConfigOption[]> };
type AdminPermissionList = { items: AdminPermission[]; total: number };
type RbacMenu = {
  id: number;
  code: string;
  parent_id: number | null;
  label: string;
  route: string | null;
  sort_order: number;
  is_active: boolean;
  actions: string[];
};
type RbacRole = {
  id: number;
  code: string;
  name: string;
  description: string | null;
  is_builtin: boolean;
  is_active: boolean;
  user_count: number;
  menu_count: number;
};
type RbacPermissionInput = { menu_code: string; actions: string[] };
type RbacScopeInput = {
  resource: string;
  scope_type: "SELF" | "OWNED_PROJECTS" | "DEPARTMENT_AND_CHILDREN" | "ALL";
  department_id: number | null;
};
type RbacRolePermissions = {
  role_id: number;
  permissions: RbacPermissionInput[];
  scopes: RbacScopeInput[];
};
type RbacUserRole = {
  id: number;
  user_id: number;
  user_name: string;
  department_name: string;
  department_path: string;
  employment_status: string;
  role_ids: number[];
  role_names: string[];
  data_scopes: Record<string, string>;
  is_system_admin: boolean;
};
type EffectivePermissionMenu = {
  menu_code: string;
  label: string;
  route: string | null;
  actions: string[];
  scope_type: string | null;
  scope_department_id: number | null;
  source_roles: string[];
};
type EffectivePermissionView = {
  user_id: number;
  user_name: string;
  roles: RbacRole[];
  menus: EffectivePermissionMenu[];
  data_scopes: Record<string, string>;
};
type Notification = {
  id: number;
  channel: string;
  status: string;
  error_message: string | null;
  retry_count: number;
  sent_at: string | null;
};
type ApprovalTask = {
  id: number;
  worklog_id: number;
  version: number;
  serial_no: string;
  submitter_user_id: number;
  approver_user_id: number;
  step_order: number;
  step_name: string | null;
  total_steps: number;
  flow_type: string | null;
  resolved_reason: string | null;
  status: string;
  comment: string | null;
  submitted_at: string;
  processed_at: string | null;
  processed_by: number | null;
  worklog: Worklog;
  notification: Notification | null;
};
type BatchApprovalResultItem = {
  task_id: number;
  success: boolean;
  message: string | null;
  worklog_id: number | null;
  status: string | null;
};
type BatchApprovalResult = {
  success_count: number;
  failed_count: number;
  results: BatchApprovalResultItem[];
};
type WorklogCalendarSummary = {
  required_workdays: number;
  filled_days: number;
  missing_days: number;
  today_missing: number;
  pending_count: number;
  rejected_count: number;
  draft_count: number;
};
type WorklogCalendarDay = {
  date: string;
  day: number;
  is_workday: boolean;
  is_today: boolean;
  is_past: boolean;
  has_worklog: boolean;
  status: string;
  status_label: string;
  worklog_id: number | null;
  quantity: number;
  holiday_name: string | null;
};
type WorklogCalendar = {
  month: string;
  summary: WorklogCalendarSummary;
  days: WorklogCalendarDay[];
};
type ReportRow = {
  name: string;
  quantity: number;
  unit?: string;
  stage?: string;
  budget_days?: number;
  actual_days?: number;
  budget_cost?: number;
  actual_cost?: number;
  remaining_cost?: number;
  cost_usage_rate?: number | null;
};
type Report = {
  scope: {
    period_start: string;
    period_end: string;
    department_name: string;
    department_options: string[];
    status: string[];
  };
  metrics: Record<string, number>;
  breakdowns: Record<string, ReportRow[]>;
  generated_at: string;
};
type AuthConfig = {
  mode: "mock" | "app";
  auth_app_id: string | null;
  feishu_login_enabled: boolean;
  auth_required: boolean;
  authenticated: boolean;
};
type IntegrationHealth = {
  mode: string;
  oauth: string;
  directory: string;
  approval: string;
  notification: string;
};
type IntegrationNotification = {
  id: number;
  notification_type: string;
  source_type: string;
  source_id: number;
  source_label: string;
  recipient_user_id?: number | null;
  recipient_name: string;
  channel: string;
  status: string;
  error_message?: string | null;
  retry_count: number;
  message_id?: string | null;
  sent_at?: string | null;
  created_at: string;
  record_kind?: "system" | "worklog";
};
type NotificationPolicy = {
  id: number;
  notification_type: string;
  label: string;
  enabled: boolean;
  send_channel: string;
  remind_days_before: number;
  schedule_time: string | null;
  target_scope: "ALL" | "DEPARTMENT" | "USER";
  target_ids: string | null;
  only_unfilled: boolean;
  updated_at: string;
};
type NotificationPolicyDraft = NotificationPolicy & {
  target_id_list: number[];
};
type WorklogFillReminderResult = {
  scanned: number;
  sent: number;
  failed: number;
  skipped: number;
};
type OrgSyncLog = {
  id: number;
  status: string;
  mode: string;
  user_count: number;
  department_count: number;
  added_user_count: number;
  updated_user_count: number;
  added_department_count: number;
  updated_department_count: number;
  duration_ms: number;
  error_message?: string | null;
  created_at: string;
};
type IntegrationOverview = {
  health: IntegrationHealth;
  summary: {
    member_count: number;
    department_count: number;
    sent_count: number;
    today_sent_count: number;
    retry_count: number;
  };
  notifications: IntegrationNotification[];
  notification_total: number;
  sync_logs: OrgSyncLog[];
  policies: NotificationPolicy[];
};
type OrgSyncLogList = {
  items: OrgSyncLog[];
  total: number;
  page: number;
  page_size: number;
  page_count: number;
};
type IntegrationNotificationList = {
  items: IntegrationNotification[];
  total: number;
  page: number;
  page_size: number;
  page_count: number;
};

const initialPage = (() => {
  const requested = new URLSearchParams(window.location.search).get("page");
  const supported: Page[] = [
    "workbench",
    "worklogs",
    "approvals",
    "approvalDetail",
    "reports",
    "projects",
    "projectDetail",
    "projectContracts",
    "expenseContractAnalysis",
    "contractDetail",
    "projectReceipts",
    "receiptDetail",
    "projectPayments",
    "paymentDetail",
    "projectExpenses",
    "laborCosts",
    "expenseDetail",
    "costReview",
    "projectBoard",
    "suppliers",
    "customers",
    "integrations",
    "adminPermissions",
    "approvalPositions",
    "configuration",
    "monthlyWorklogLedger",
    "adminWorklogs",
  ];
  return supported.includes(requested as Page)
    ? (requested as Page)
    : ("workbench" as Page);
})();
const page = ref<Page>(initialPage);
const mobileManagementOpen = ref(false);
const loading = ref(false);
const authLoading = ref(true);
const authRequired = ref(false);
const authMode = ref<"mock" | "app">("mock");
const feishuLoginEnabled = ref(false);
const authAppId = ref("");
const AUTH_TOKEN_STORAGE_KEY = "xinye-feishu-access-token";
const readStoredAuthToken = () => {
  try {
    return window.sessionStorage.getItem(AUTH_TOKEN_STORAGE_KEY) || "";
  } catch {
    return "";
  }
};
const authAccessToken = ref(readStoredAuthToken());
const storeAuthToken = (token: string) => {
  authAccessToken.value = token;
  try {
    if (token) window.sessionStorage.setItem(AUTH_TOKEN_STORAGE_KEY, token);
    else window.sessionStorage.removeItem(AUTH_TOKEN_STORAGE_KEY);
  } catch {
    // The in-memory token remains available when WebView storage is unavailable.
  }
};
const errorMessage = ref("");
const successMessage = ref("");
const projects = ref<Project[]>([]);
const managedProjects = ref<Project[]>([]);
const customers = ref<Customer[]>([]);
const suppliers = ref<Supplier[]>([]);
const projectContracts = ref<ProjectContract[]>([]);
const incomeContractOptions = ref<ProjectContract[]>([]);
const expenseContractOptions = ref<ProjectContract[]>([]);
const incomeContractsLoading = ref(false);
const expenseContractsLoading = ref(false);
const projectContractStages = ref<ProjectContractStage[]>([]);
const receipts = ref<Receipt[]>([]);
const payments = ref<Payment[]>([]);
const receiptLedgerRows = ref<ReceiptLedgerRow[]>([]);
const receiptLedgerSummary = ref<ReceiptLedgerSummary>({
  contract_amount: 0,
  receivable_amount: 0,
  received_amount: 0,
  unreceived_amount: 0,
  current_plan_amount: 0,
  current_actual_amount: 0,
  completion_rate: null,
  overdue_unreceived_amount: 0,
});
const receiptLedgerLoading = ref(false);
const receiptLedgerMonth = ref(applicationDate().slice(0, 7));
const receiptLedgerProject = ref(0);
const receiptLedgerCustomer = ref(0);
const receiptLedgerStatus = ref("");
const receiptLedgerKeyword = ref("");
const receiptPlanFormOpen = ref(false);
const editingReceiptPlan = ref<ReceiptLedgerRow | null>(null);
const receiptPlanForm = reactive({
  period_month: applicationDate().slice(0, 7),
  contract_id: 0,
  plan_amount: 0,
  progress_note: "",
  expected_finish_date: "",
  remark: "",
});
const paymentPlans = ref<PaymentPlan[]>([]);
const paymentPlanSummary = ref<PaymentPlanSummary>({
  planned_amount: 0,
  current_month_amount: 0,
  urgent_amount: 0,
  contract_stage_amount: 0,
  project_expense_amount: 0,
  personal_payee_amount: 0,
  converted_amount: 0,
});
const paymentPlansLoading = ref(false);
const paymentPlanMonth = ref(applicationDate().slice(0, 7));
const paymentPlanProject = ref(0);
const paymentPlanSource = ref("");
const paymentPlanPayeeType = ref("");
const paymentPlanStatus = ref("");
const paymentPlanKeyword = ref("");
const paymentPlanFormOpen = ref(false);
const selectedPaymentPlan = ref<PaymentPlan | null>(null);
const editingPaymentPlanId = ref<number | null>(null);
const paymentPlanForm = reactive({
  period_month: applicationDate().slice(0, 7),
  department_id: null as number | null,
  handler_user_id: null as number | null,
  payment_category: "采购货款",
  source_type: "CONTRACT_STAGE" as "CONTRACT_STAGE" | "PROJECT_EXPENSE" | "MANUAL",
  project_id: null as number | null,
  contract_id: null as number | null,
  contract_stage_id: null as number | null,
  payee_type: "SUPPLIER" as "SUPPLIER" | "COMPANY" | "EMPLOYEE" | "EXTERNAL_PERSON" | "OTHER",
  payee_ref_id: null as number | null,
  payee_name_snapshot: "",
  payee_bank_snapshot: "",
  payee_account: "",
  planned_amount: 0,
  payment_method: "银行转账",
  planned_pay_date: applicationDate(),
  purpose: "",
  has_finance_material: true,
  is_urgent: false,
  status: "SUBMITTED" as "DRAFT" | "SUBMITTED" | "CANCELLED",
  remark: "",
});
const businessAnalysis = ref<BusinessAnalysis | null>(null);
const businessAnalysisLoading = ref(false);
const businessAnalysisMonth = ref(applicationDate().slice(0, 7));
const expenseAnalysis = ref<ExpenseContractAnalysis | null>(null);
const expenseAnalysisLoading = ref(false);
const expenseAnalysisError = ref("");
const expenseAnalysisSupplier = ref(0);
const expenseAnalysisProject = ref(0);
const expenseAnalysisStatus = ref("");
const expenseAnalysisKeyword = ref("");
const expenseAnalysisSupplierOptions = ref<{ id: number; name: string }[]>([]);
const expenseAnalysisProjectOptions = ref<{ id: number; name: string }[]>([]);
const expenseAnalysisContract = ref(0);
const expenseAnalysisIssue = ref("");
const visibleExpenseAnalysisStages = computed(() => (expenseAnalysis.value?.stages || []).filter((item) => {
  if (expenseAnalysisContract.value && item.contract_id !== expenseAnalysisContract.value) return false;
  if (expenseAnalysisIssue.value === "missing") return !item.planned_date;
  if (expenseAnalysisIssue.value === "pending") return item.pending_amount > 0;
  if (expenseAnalysisIssue.value === "overpaid") return item.paid_amount > item.amount + 0.01;
  return true;
}));
const expenseAnalysisContractRows = computed(() => {
  const stagesByContract = new Map<number, ExpenseContractAnalysis["stages"]>();
  for (const stage of expenseAnalysis.value?.stages || []) {
    const stages = stagesByContract.get(stage.contract_id) || [];
    stages.push(stage);
    stagesByContract.set(stage.contract_id, stages);
  }
  return (expenseAnalysis.value?.contracts || []).map((contract) => {
    const stages = stagesByContract.get(contract.id) || [];
    return { ...contract, stages, currentStage: stages.find((stage) => stage.remaining_amount > 0) || null };
  });
});
const visibleExpenseAnalysisContractGroups = computed(() => {
  const visibleStageIds = new Set(visibleExpenseAnalysisStages.value.map((stage) => stage.id));
  return expenseAnalysisContractRows.value
    .filter((contract) => !expenseAnalysisContract.value || contract.id === expenseAnalysisContract.value)
    .map((contract) => ({ ...contract, visibleStages: contract.stages.filter((stage) => visibleStageIds.has(stage.id)) }))
    .filter((contract) => !expenseAnalysisIssue.value || contract.visibleStages.length > 0);
});
const projectExpenses = ref<ProjectCostEntry[]>([]);
const projectExpenseTotal = ref(0);
const expensePage = ref(1);
const expensePageSize = ref(20);
const expenseFilterProject = ref(0);
const expenseFilterType = ref("");
const expenseFilterStatus = ref("");
const expenseFilterStart = ref("");
const expenseFilterEnd = ref("");
const expenseFilterKeyword = ref("");
const expenseFormOpen = ref(false);
const expenseFormSaving = ref(false);
const selectedExpense = ref<ProjectCostEntry | null>(null);
const pendingExpenseFiles = ref<File[]>([]);
const costEntrySummary = ref<Record<string, number>>({});
const costEntryForm = reactive({
  entry_kind: "PROJECT_EXPENSE" as "PROJECT_EXPENSE" | "PERSONNEL_COST",
  project_id: 0,
  budget_item_id: null as number | null,
  amount: 0,
  amount_without_tax: 0,
  tax_rate: 0,
  tax_amount: 0,
  occurred_on: applicationDate(),
  accounting_month: applicationDate().slice(0, 7),
  fill_date: applicationDate(),
  description: "",
  version: 1,
});
const costReviewTab = ref<"pending" | "processed" | "all">("pending");
const costReviewItems = ref<CostReviewItem[]>([]);
const costReviewTotal = ref(0);
const costReviewPage = ref(1);
const expenseFilterMonth = ref("");
const costReviewCounts = reactive({ pending: 0, processed: 0 });
const costReviewProcessingKeys = ref<Set<string>>(new Set());
const costRejectTarget = ref<CostReviewItem | null>(null);
const costEntryActionComment = ref("");
const costEntryApproving = ref(false);
const costEntryRejectOpen = ref(false);
const costEntryRejectReason = ref("");
const costEntryReverseOpen = ref(false);
const costEntryReverseReason = ref("");
const expenseTasks = ref<WorkflowTask[]>([]);
const expenseTaskTab = ref<"PENDING" | "DONE">("PENDING");
const expenseActionComment = ref("");
const expensePaymentOpen = ref(false);
const expensePaymentForm = reactive({ payment_date: applicationDate(), amount: 0, company_account: "", voucher_note: "", comment: "" });
const approvalPositions = ref<ApprovalPosition[]>([]);
const positionFormOpen = ref(false);
const editingPosition = ref<ApprovalPosition | null>(null);
const positionMemberKeyword = ref("");
const positionForm = reactive({ name: "", description: "", status: "ACTIVE", member_ids: [] as number[] });
const selectedReceipt = ref<Receipt | null>(null);
const selectedPayment = ref<Payment | null>(null);
const projectBoardRows = ref<ProjectBoardRow[]>([]);
const boardProjectOptions = ref<ProjectBoardOption[]>([]);
const boardProjectOptionsLoading = ref(false);
const projectBoardInsightsData = ref<ProjectBoardInsights | null>(null);
const projectFinance = ref<ProjectFinance | null>(null);
const projectAnalysis = ref<ProjectAnalysis | null>(null);
const projectAnalysisLoading = ref(false);
const projectAnalysisError = ref("");
const analysisSettlementTab = ref<"income" | "expense">("income");
const projectFinanceTab = ref<"contracts" | "receipts" | "payments">("contracts");
const projectDetailReceipts = ref<Receipt[]>([]);
const projectDetailPayments = ref<Payment[]>([]);
const expandedAnalysisStages = ref<Set<number>>(new Set());
const workbenchOverview = ref<WorkbenchOverview | null>(null);
const workbenchLoading = ref(false);
const projectDetailTab = ref("overview");
const projectAuditLogs = ref<AuditEntry[]>([]);
const selectedManagedProject = ref<Project | null>(null);
const projectActionMenuId = ref<number | null>(null);
const projectListLoading = ref(false);
const projectListTotal = ref(0);
const configOptions = ref<Record<string, ConfigOption[]>>({});
const adminConfigOptions = ref<Record<string, ConfigOption[]>>({});
const workCalendarOverrides = ref<Record<string, WorkCalendarDay>>({});
const adminWorkCalendarItems = ref<WorkCalendarDay[]>([]);
const workCalendarYear = ref(new Date().getFullYear());
const workCalendarLoading = ref(false);
const workCalendarFormOpen = ref(false);
const workCalendarForm = reactive({
  calendar_date: applicationDate(),
  day_type: "HOLIDAY" as "WORKDAY" | "HOLIDAY",
  name: "",
  source: "",
});
const configurationCategory = ref("project_stage");
const configurationLoading = ref(false);
const configurationFormOpen = ref(false);
const configurationEditingId = ref<number | null>(null);
const classificationCatalog = ref<ClassificationCatalog>({
  project_category: [],
});
const classificationLoading = ref(false);
const classificationTreeKey = ref<"project_category">("project_category");
const classificationFormOpen = ref(false);
const classificationEditingId = ref<number | null>(null);
const classificationForm = reactive({
  tree: "project_category" as "project_category",
  parent_id: null as number | null,
  value: "",
  label: "",
  sort_order: 10,
  is_active: true,
});
const configurationForm = reactive({
  category: "project_stage",
  value: "",
  label: "",
  sort_order: 1,
  is_active: true,
});
const orgApprovalConfig = ref<OrgApprovalConfig>({
  departments: [],
  users: [],
  market_department_id: null,
});
const orgApprovalLoading = ref(false);
const orgApprovalUserKeyword = ref("");
const orgApprovalDepartmentKeyword = ref("");
const demoUsers = ref<DemoUser[]>([]);
const departments = ref<OrgDepartment[]>([]);
const worklogs = ref<Worklog[]>([]);
const lastCreatedWorklog = computed(() =>
  worklogs.value.reduce<Worklog | null>(
    (latest, item) => (!latest || item.id > latest.id ? item : latest),
    null,
  ),
);
const adminWorklogs = ref<AdminWorklog[]>([]);
const adminWorklogTotal = ref(0);
const adminPage = ref(1);
const adminPageSize = ref(20);
const adminPageSizeMode = ref("20");
const adminPageCount = ref(1);
const adminSummary = ref<Record<string, number>>({
  quantity: 0,
  approved_quantity: 0,
  count: 0,
  approved_count: 0,
  pending_count: 0,
  draft_count: 0,
  rejected_count: 0,
});
const adminDepartmentOptions = ref<string[]>([]);
const adminLoading = ref(false);
const adminDepartment = ref("");
const adminUserId = ref(0);
const adminProjectId = ref(0);
const adminStatus = ref("");
const adminPeriodStart = ref("");
const adminPeriodEnd = ref("");
const adminWorklogFormOpen = ref(false);
const monthlyLedgerItems = ref<WorklogMonthlyLedgerItem[]>([]);
const monthlyLedgerDetails = ref<WorklogMonthlyLedgerDetails | null>(null);
const monthlyLedgerPrintData = ref<WorklogMonthlyLedgerPrintView | null>(null);
const monthlyLedgerLoading = ref(false);
const monthlyLedgerDetailLoading = ref(false);
const monthlyLedgerPrintLoading = ref(false);
const monthlyLedgerPrintOpen = ref(false);
const monthlyLedgerMonth = ref(applicationDate().slice(0, 7));
const monthlyLedgerProjectKeyword = ref("");
const monthlyLedgerProjectType = ref("");
const monthlyLedgerProjectStatus = ref("");
const monthlyLedgerDepartment = ref("");
const monthlyLedgerOwnerId = ref(0);
const monthlyLedgerDepartmentOptions = ref<string[]>([]);
const monthlyLedgerSummary = ref<Record<string, number>>({
  total_projects: 0,
  total_days: 0,
  approved_days: 0,
  pending_days: 0,
  rejected_days: 0,
});
const adminPermissions = ref<AdminPermission[]>([]);
const adminPermissionKeyword = ref("");
const adminPermissionLoading = ref(false);
const adminPermissionSavingId = ref<number | null>(null);
const adminPermissionFormOpen = ref(false);
const rbacRoles = ref<RbacRole[]>([]);
const rbacMenus = ref<RbacMenu[]>([]);
const rbacRolePermissions = ref<RbacRolePermissions | null>(null);
const rbacUserRoles = ref<RbacUserRole[]>([]);
const rbacActiveRoleId = ref(0);
const rbacAccessTab = ref<"roles" | "users">("roles");
const rbacRoleLoading = ref(false);
const rbacRoleSaving = ref(false);
const rbacRoleFormOpen = ref(false);
const rbacRoleEditingId = ref<number | null>(null);
const rbacRoleForm = reactive({
  code: "",
  name: "",
  description: "",
  is_active: true,
});
const rbacUserKeyword = ref("");
const rbacUserRoleFormOpen = ref(false);
const rbacUserRoleSaving = ref(false);
const rbacUserRoleForm = reactive({
  user_id: 0,
  role_ids: [] as number[],
  scope_type: "OWNED_PROJECTS" as RbacScopeInput["scope_type"],
  scope_department_id: null as number | null,
});
const rbacEffectiveOpen = ref(false);
const rbacEffectiveLoading = ref(false);
const rbacEffective = ref<EffectivePermissionView | null>(null);
const adminPermissionForm = reactive({
  user_id: 0,
  can_manage_projects: false,
  can_manage_contracts: false,
  can_manage_receipts: false,
  can_manage_payments: false,
  can_view_project_board: false,
  can_manage_counterparties: false,
  can_approve_cash: false,
  can_manage_worklogs: false,
  can_manage_integrations: false,
  can_manage_admins: false,
  can_manage_configuration: false,
  project_data_scope: "OWNED" as "OWNED" | "DEPARTMENT" | "ALL",
  scope_department_id: null as number | null,
  is_active: true,
});
const adminEditingId = ref<number | null>(null);
const adminForm = reactive({
  project_id: 0,
  project_type: "RND_PROJECT",
  stage: "开发",
  work_type: "PROJECT",
  work_status: "LOCAL",
  fill_date: "",
  start_date: "",
  end_date: "",
  quantity: 1,
  unit: "DAY",
  description: "",
});
const permissionLabels: Array<{
  key: ManagementPermission;
  field: AdminPermissionField;
  label: string;
}> = [
  { key: "projects", field: "can_manage_projects", label: "项目管理" },
  { key: "contracts", field: "can_manage_contracts", label: "项目合同" },
  { key: "receipts", field: "can_manage_receipts", label: "合同收款" },
  { key: "payments", field: "can_manage_payments", label: "合同付款" },
  { key: "receipt_ledger", field: "can_manage_receipts", label: "回款台账" },
  { key: "payment_plan", field: "can_manage_payments", label: "付款计划" },
  { key: "business_analysis", field: "can_view_project_board", label: "经营分析" },
  { key: "project_board", field: "can_view_project_board", label: "项目看板" },
  {
    key: "counterparties",
    field: "can_manage_counterparties",
    label: "客户与供应商",
  },
  { key: "cash_approval", field: "can_approve_cash", label: "出纳审批" },
  { key: "worklogs", field: "can_manage_worklogs", label: "工时管理" },
  {
    key: "integrations",
    field: "can_manage_integrations",
    label: "集成与通知",
  },
  { key: "admins", field: "can_manage_admins", label: "权限管理" },
  {
    key: "configuration",
    field: "can_manage_configuration",
    label: "基础配置",
  },
];
const pendingApprovals = ref<ApprovalTask[]>([]);
const processedApprovals = ref<ApprovalTask[]>([]);
const approvalTab = ref<"pending" | "processed">("pending");
const selectedApprovalIds = ref<number[]>([]);
const batchApprovalBusy = ref(false);
const worklogCalendarMonth = ref(applicationDate().slice(0, 7));
const worklogCalendar = ref<WorklogCalendar | null>(null);
const worklogCalendarLoading = ref(false);
const report = ref<Report | null>(null);
const integrationHealth = ref<IntegrationHealth>({
  mode: "mock",
  oauth: "mock-ok",
  directory: "mock-ok",
  approval: "local-only",
  notification: "mock",
});
const integrationOverview = ref<IntegrationOverview | null>(null);
const integrationOverviewLoading = ref(false);
const integrationView = ref<"overview" | "notifications">("overview");
const integrationNotificationType = ref("");
const integrationNotificationStatus = ref("");
const integrationNotificationPage = ref(1);
const integrationNotificationPageSize = ref(20);
const integrationNotificationPageCount = ref(0);
const integrationNotificationTotal = ref(0);
const integrationSyncPage = ref(1);
const integrationSyncPageCount = ref(0);
const integrationSyncTotal = ref(0);
const selectedIntegrationNotification = ref<IntegrationNotification | null>(null);
const selectedIntegrationSync = ref<OrgSyncLog | null>(null);
const selectedBoardAgingBucket = ref<{ title: string; bucket: ProjectBoardAgingBucket } | null>(null);
const integrationPolicies = ref<NotificationPolicy[]>([]);
const integrationPolicyEditOpen = ref(false);
const integrationPolicyDraft = ref<NotificationPolicyDraft[]>([]);
const integrationPolicyBatchSaving = ref(false);
const worklogReminderRunning = ref(false);
const selectedTask = ref<ApprovalTask | null>(null);
const selectedStatus = ref("");
const projectQuery = ref("");
const projectPickerOpen = ref(false);
const worklogProjectOptions = ref<WorklogProjectOption[]>([]);
const worklogProjectOptionsLoading = ref(false);
let worklogProjectOptionsRequest = 0;
const projectSearchInput = ref<HTMLInputElement | null>(null);
const projectOptionsList = ref<HTMLElement | null>(null);
const reportDepartment = ref("");
const reportUserId = ref(0);
const reportProjectId = ref(0);
const reportWorkType = ref("");
const reportStatus = ref("");
const reportPeriodStart = ref(`${applicationDate().slice(0, 8)}01`);
const reportPeriodEnd = ref(applicationDate());
const exportReadyUrl = ref("");
const currentTime = ref(new Date());
let clockTimer: ReturnType<typeof setInterval> | null = null;
let statusRefreshTimer: ReturnType<typeof setInterval> | null = null;
let statusRefreshBusy = false;
const editingId = ref<number | null>(null);
const rejectionReason = ref("");
const activeUserId = ref(1);
const editingProjectId = ref<number | null>(null);
const projectFormOpen = ref(false);
const projectFilterType = ref("");
const projectFilterSubCategory = ref("");
const projectFilterStatus = ref("");
const projectFilterDepartment = ref(0);
const projectFilterOwner = ref(0);
const projectFilterCustomer = ref(0);
const projectFilterKeyword = ref("");
const projectDataScope = ref<"OWNED" | "ALL">("OWNED");
const projectDepartmentPickerOpen = ref(false);
const projectDepartmentExpanded = ref<Set<number>>(new Set());
const projectPage = ref(1);
const projectPageSize = ref(20);
const projectPageSizeMode = ref("20");
const contractsLoading = ref(false);
const receiptsLoading = ref(false);
const paymentsLoading = ref(false);
const boardLoading = ref(false);
const counterpartiesLoading = ref(false);
const contractTab = ref<"INCOME" | "EXPENSE">("INCOME");
const contractFilterProject = ref(0);
const contractFilterType = ref("");
const contractFilterCounterparty = ref(0);
const contractFilterStatus = ref("");
const contractFilterStart = ref("");
const contractFilterEnd = ref("");
const contractFilterKeyword = ref("");
const editingContractProjectName = ref("");
const contractProjectsLoading = ref(false);
const contractProjectsError = ref("");
const contractProjectOptions = computed(() => {
  const options = projects.value.map(({ id, name }) => ({ id, name }));
  const currentId = Number(contractForm.project_id);
  if (currentId && editingContractProjectName.value && !options.some((item) => item.id === currentId)) {
    options.unshift({ id: currentId, name: editingContractProjectName.value });
  }
  return options;
});
const contractCounterpartyOptions = computed(() =>
  (contractFilterType.value || contractTab.value) === "INCOME" ? customers.value : suppliers.value,
);
const selectContractTab = (tab: "INCOME" | "EXPENSE") => {
  contractTab.value = tab;
  contractFilterType.value = "";
  contractFilterCounterparty.value = 0;
  void refreshContracts();
};
const contractFormOpen = ref(false);
const editingContractId = ref<number | null>(null);
const selectedContract = ref<ProjectContract | null>(null);
const contractDetailReturnPage = ref<Page>("projectContracts");
const contractDetailStages = ref<ProjectContractStage[]>([]);
const contractAttachments = ref<ContractAttachment[]>([]);
const contractAttachmentsLoading = ref(false);
const contractAttachmentUploading = ref(false);
const pendingContractFiles = ref<File[]>([]);
const attachmentPreviewOpen = ref(false);
const attachmentPreviewLoading = ref(false);
const attachmentPreviewUrl = ref("");
const attachmentPreviewError = ref("");
const attachmentPreviewItem = ref<DocumentAttachment | null>(null);
const receiptAttachments = ref<DocumentAttachment[]>([]);
const paymentAttachments = ref<DocumentAttachment[]>([]);
const receiptAttachmentsLoading = ref(false);
const paymentAttachmentsLoading = ref(false);
const cashAttachmentUploading = ref<"RECEIPT" | "PAYMENT" | "">("");
const pendingReceiptFiles = ref<File[]>([]);
const pendingPaymentFiles = ref<File[]>([]);
const contractDetailLoading = ref(false);
const contractDetailError = ref("");
const contractForm = reactive({
  contract_no: "",
  name: "",
  project_id: 0,
  contract_type: "INCOME" as "INCOME" | "EXPENSE",
  counterparty_type: "CUSTOMER" as "CUSTOMER" | "SUPPLIER",
  counterparty_id: 0,
  amount: 0,
  amount_without_tax: 0,
  tax_rate: 0,
  tax_amount: 0,
  budget_item_id: null as number | null,
  sign_date: "",
  start_date: "",
  end_date: "",
  status: "ACTIVE",
  description: "",
});
const projectBudgetModalOpen = ref(false);
const projectBudgetLoading = ref(false);
const selectedBudgetProject = ref<Project | null>(null);
const projectBudgetItems = ref<ProjectBudgetItem[]>([]);
const projectWorkdayBudget = ref<ProjectWorkdayBudget | null>(null);
const projectWorkdayBudgetInput = ref(0);
const projectWorkdayBudgetSaving = ref(false);
const projectMembersModalOpen = ref(false);
const projectMembersLoading = ref(false);
const selectedMembersProject = ref<Project | null>(null);
const projectMembers = ref<ProjectMember[]>([]);
const projectMembersKeyword = ref("");
const projectMembersIncludeInactive = ref(false);
const organizationPickerOpen = ref(false);
const organizationPickerKeyword = ref("");
const organizationPickerDepartmentId = ref(0);
const organizationPickerSelectedIds = ref<number[]>([]);
const organizationPickerSaving = ref(false);
const stageFormOpen = ref(false);
const stageListOpen = ref(false);
const stageContractId = ref(0);
const stageContractIsExpense = computed(() =>
  (selectedContract.value?.id === stageContractId.value ? selectedContract.value : projectContracts.value.find((item) => item.id === stageContractId.value))?.contract_type === "EXPENSE",
);
const contractStagesLoading = ref(false);
const editingStageId = ref<number | null>(null);
const stageForm = reactive({
  name: "",
  amount: 0,
  amount_without_tax: 0,
  tax_rate: 0,
  tax_amount: 0,
  planned_date: "",
  payment_applied_at: "",
  remind_days_before: 7,
  reminder_paused: false,
  sort_order: 0,
  status: "PENDING",
});
const receiptFilterProject = ref(0);
const receiptFilterStatus = ref("");
const receiptFilterContract = ref(0);
const receiptFilterStart = ref("");
const receiptFilterEnd = ref("");
const receiptFilterKeyword = ref("");
const receiptTab = ref<"pending" | "all">("pending");
const receiptFormOpen = ref(false);
const editingReceiptId = ref<number | null>(null);
const receiptForm = reactive({
  contract_id: 0,
  stage_id: null as number | null,
  amount: 0,
  amount_without_tax: 0,
  tax_rate: 0,
  tax_amount: 0,
  receipt_date: applicationDate(),
  payer_name: "",
  payer_bank_name: "",
  payer_bank_account: "",
  comment: "",
});
const paymentFilterProject = ref(0);
const paymentFilterStatus = ref("");
const paymentFilterContract = ref(0);
const paymentFilterStart = ref("");
const paymentFilterEnd = ref("");
const paymentFilterKeyword = ref("");
const paymentTab = ref<"pending" | "all">("pending");
const paymentFormOpen = ref(false);
const editingPaymentId = ref<number | null>(null);
const paymentForm = reactive({
  contract_id: 0,
  stage_id: null as number | null,
  amount: 0,
  amount_without_tax: 0,
  tax_rate: 0,
  tax_amount: 0,
  payment_date: applicationDate(),
  payee_name: "",
  payee_bank_name: "",
  payee_bank_account: "",
  comment: "",
});
const receiptCounterpartyRequest = ref(0);
const paymentCounterpartyRequest = ref(0);
const paymentPlanCounterpartyRequest = ref(0);
const customerFormOpen = ref(false);
const editingCustomerId = ref<number | null>(null);
const customerForm = reactive({
  code: "",
  name: "",
  short_name: "",
  unified_credit_code: "",
  contact_name: "",
  contact_phone: "",
  contact_email: "",
  address: "",
  office_address: "",
  license_expiry_date: "",
  bank_name: "",
  bank_branch: "",
  bank_account: "",
  invoice_title: "",
  taxpayer_id: "",
  invoice_address: "",
  invoice_phone: "",
  notes: "",
  status: "ACTIVE",
});
const supplierFormOpen = ref(false);
const editingSupplierId = ref<number | null>(null);
const supplierForm = reactive({
  code: "",
  name: "",
  short_name: "",
  unified_credit_code: "",
  contact_name: "",
  contact_phone: "",
  contact_email: "",
  address: "",
  office_address: "",
  license_expiry_date: "",
  bank_name: "",
  bank_branch: "",
  bank_account: "",
  invoice_title: "",
  taxpayer_id: "",
  invoice_address: "",
  invoice_phone: "",
  notes: "",
  status: "ACTIVE",
});
const counterpartyKeyword = ref("");
const counterpartyStatus = ref("");
const importModalOpen = ref(false);
const importResource = ref<ImportResource>("customers");
const importFile = ref<File | null>(null);
const importPreview = ref<ImportPreview | null>(null);
const importLoading = ref(false);
// 人工成本结转支持导入后直接提交费用复核；其余资源恒为草稿。
const importSubmitAfter = ref(false);
const boardFilterProject = ref(0);
const boardFilterType = ref("");
const boardFilterStatus = ref("");
const boardFilterDepartment = ref(0);
const boardFilterOwner = ref(0);
const boardFilterCustomer = ref(0);
const boardDataScope = ref<"OWNED" | "ALL">("OWNED");
const boardChartEl = ref<HTMLElement | null>(null);
const boardProfitChartEl = ref<HTMLElement | null>(null);
const boardTrendChartEl = ref<HTMLElement | null>(null);
const boardReceivableAgingChartEl = ref<HTMLElement | null>(null);
const boardPayableAgingChartEl = ref<HTMLElement | null>(null);
const syncSummary = ref("");
const projectChartEl = ref<HTMLElement | null>(null);
const trendChartEl = ref<HTMLElement | null>(null);
const userChartEl = ref<HTMLElement | null>(null);
const departmentChartEl = ref<HTMLElement | null>(null);
const stageChartEl = ref<HTMLElement | null>(null);
const statusChartEl = ref<HTMLElement | null>(null);
const projectStageChartEl = ref<HTMLElement | null>(null);
const workTypeChartEl = ref<HTMLElement | null>(null);
const projectKindChartEl = ref<HTMLElement | null>(null);
const projectStageShareChartEl = ref<HTMLElement | null>(null);
const budgetActualChartEl = ref<HTMLElement | null>(null);
const costBudgetActualChartEl = ref<HTMLElement | null>(null);
const projectCostChartEl = ref<HTMLElement | null>(null);
const departmentCostChartEl = ref<HTMLElement | null>(null);
const chartInstances: ECharts[] = [];
const statusSyncedAt = ref("");
const user = ref<DemoUser>({
  id: 1,
  name: "杨阳",
  department_name: "研发中心",
});
const form = reactive({
  project_id: 0,
  project_type: "",
  stage: "开发",
  work_type: "PROJECT",
  work_status: "LOCAL",
  fill_date: applicationDate(),
  start_date: applicationDate(),
  end_date: applicationDate(),
  quantity: 1,
  unit: "DAY",
  description: "",
});
const projectForm = reactive({
  code: "",
  name: "",
  project_type: "RND_PROJECT",
  project_sub_category: null as string | null,
  owner_user_id: 0,
  department_id: 0,
  approver_user_id: 0,
  leader_user_id: 0,
  customer_id: null as number | null,
  start_date: "",
  planned_end_date: "",
  description: "",
  status: "ACTIVE",
  allow_worklog: true,
});
const expenseForm = reactive({
  expense_type: "PROJECT_COST" as "TRAVEL" | "INVOICE" | "OTHER" | "PROJECT_COST" | "LABOR_COST",
  project_id: 0,
  occurred_on: applicationDate(),
  amount: 0,
  cost_amount: 0,
  budget_item_id: null as number | null,
  requires_payment: true,
  payee_name: "",
  payee_bank_name: "",
  payee_bank_account: "",
  payment_due_date: "",
  purpose: "",
  notes: "",
  invoice_code: "",
  invoice_no: "",
  supplier_id: null as number | null,
  detail: {} as Record<string, string | number | boolean | null>,
});

const isCalendarWorkday = (dateText: string) => {
  const override = workCalendarOverrides.value[dateText];
  if (override) return override.day_type === "WORKDAY";
  const parsed = Date.parse(`${dateText}T00:00:00Z`);
  if (!Number.isFinite(parsed)) return false;
  const day = new Date(parsed).getUTCDay();
  return day !== 0 && day !== 6;
};

const addIsoDay = (dateText: string) => {
  const parsed = Date.parse(`${dateText}T00:00:00Z`);
  if (!Number.isFinite(parsed)) return "";
  const next = new Date(parsed);
  next.setUTCDate(next.getUTCDate() + 1);
  return next.toISOString().slice(0, 10);
};

const worklogDayCount = (startDate: string, endDate: string) => {
  if (!startDate || !endDate || startDate > endDate) return 0;
  let count = 0;
  for (let current = startDate; current && current <= endDate; current = addIsoDay(current)) {
    if (isCalendarWorkday(current)) count += 1;
  }
  return count;
};

const syncWorklogQuantity = (target: { start_date: string; end_date: string; quantity: number }) => {
  target.quantity = worklogDayCount(target.start_date, target.end_date);
};

watch(
  () => [form.start_date, form.end_date],
  () => syncWorklogQuantity(form),
);
watch(
  () => [adminForm.start_date, adminForm.end_date],
  () => syncWorklogQuantity(adminForm),
);
watch(
  () => [contractForm.project_id, contractForm.contract_type],
  async ([projectId, contractType]) => {
    if (contractType === "INCOME") {
      contractForm.budget_item_id = null;
      return;
    }
    const rows = await loadProjectBudgetItems(Number(projectId || 0));
    if (contractForm.budget_item_id && !rows.some((item) => item.id === contractForm.budget_item_id)) {
      contractForm.budget_item_id = null;
    }
  },
);
watch(
  () => expenseForm.project_id,
  async (projectId) => {
    const rows = await loadProjectBudgetItems(Number(projectId || 0));
    if (expenseForm.budget_item_id && !rows.some((item) => item.id === expenseForm.budget_item_id)) {
      expenseForm.budget_item_id = null;
    }
  },
);

const authHeaders = (initial?: HeadersInit) => {
  const headers = new Headers(initial);
  if (authAccessToken.value) {
    headers.set("Authorization", `Bearer ${authAccessToken.value}`);
    headers.set("X-Xinye-Session", authAccessToken.value);
  }
  if (authMode.value === "mock")
    headers.set("X-Demo-User-Id", String(activeUserId.value));
  return headers;
};

const clearAuthOnUnauthorized = (status: number) => {
  if (status !== 401) return;
  storeAuthToken("");
  authRequired.value = true;
};

const backendErrorLabel = (code: string) =>
  ({
    AUTH_REQUIRED: "请使用飞书账号登录后继续",
    PERMISSION_REQUIRED: "当前账号没有访问权限",
    ADMIN_PERMISSION_REQUIRED: "当前账号没有后台管理权限",
    FEISHU_USER_NOT_SYNCED: "当前飞书用户尚未同步到系统",
    FEISHU_USER_INACTIVE: "当前飞书用户已停用",
    FEISHU_OAUTH_NOT_CONFIGURED: "飞书登录尚未配置",
    FEISHU_OAUTH_FAILED: "飞书登录失败，请稍后重试",
    INVALID_DEPARTMENT: "部门无效或未启用",
    INVALID_CONFIG_CATEGORY: "配置分类无效",
    INVALID_CONFIG_PARENT: "上级分类无效",
    CONFIG_OPTION_EXISTS: "配置项已存在",
    CONFIG_OPTION_NOT_FOUND: "配置项不存在",
    CONFIG_OPTION_IN_USE: "配置项正在使用，不能删除",
    CONFIG_OPTION_HAS_CHILDREN: "该配置项存在下级分类，不能删除",
    BUILTIN_CONFIG_OPTION_DISABLE_ONLY: "内置配置项只能停用，不能删除",
    PROJECT_NOT_FOUND: "项目不存在",
    PROJECT_OUT_OF_SCOPE: "当前账号没有该项目的数据权限",
    PROJECT_CODE_EXISTS: "项目编号已存在",
    PROJECT_ALREADY_DELETED: "项目已删除",
    PROJECT_NOT_FILLABLE: "该项目当前不允许填报工时",
    PROJECT_MEMBERSHIP_REQUIRED: "你不在该项目的有效人员名单中",
    PROJECT_MEMBER_INACTIVE: "你已退出该项目，不能继续填报",
    PROJECT_MEMBER_NOT_FOUND: "项目人员记录不存在",
    PROJECT_OWNER_CANNOT_REMOVE: "项目负责人不能移除，请先变更负责人",
    WORKDAY_BUDGET_NOT_CONFIGURED: "项目尚未配置人天预算，不能提交工时",
    WORKDAY_BUDGET_EXCEEDED: "本次填报将超过项目剩余人天",
    WORKDAY_BUDGET_BELOW_OCCUPIED: "人天预算不能低于当前已占用人天",
    WORKDAY_BUDGET_HALF_DAY_REQUIRED: "人天预算必须按 0.5 人天递增",
    BUDGET_ITEM_REQUIRED: "请选择预算项",
    LABOR_BUDGET_ITEM_REQUIRED: "请先配置人工费用预算项",
    BUDGET_ITEM_NOT_FOUND: "预算项不存在",
    BUDGET_ITEM_INACTIVE: "预算项已停用",
    BUDGET_ITEM_SOURCE_MISMATCH: "预算项不适用于当前单据",
    PROJECT_BUDGET_ITEM_NOT_FOUND: "项目预算项不存在",
    BUDGET_TEMPLATE_FIXED: "固定预算模板不能修改",
    BUDGET_TEMPLATE_NOT_FOUND: "预算模板不存在",
    CONTRACT_NOT_FOUND: "合同不存在",
    CONTRACT_NO_EXISTS: "合同编号已存在",
    CONTRACT_TYPE_MISMATCH: "合同类型与当前业务不匹配",
    CONTRACT_STAGE_SUM_MISMATCH: "合同阶段金额合计不能超过合同金额",
    CONTRACT_HAS_CASH_DOCUMENTS: "合同已有收付款单，不能删除",
    STAGE_NOT_FOUND: "合同阶段不存在",
    STAGE_NOT_MATCH_CONTRACT: "合同阶段不属于当前合同",
    STAGE_REMAINING_INSUFFICIENT: "阶段剩余金额不足",
    STAGE_HAS_CASH_DOCUMENTS: "阶段已有收付款单，不能删除",
    RECEIPT_NOT_FOUND: "合同收款单不存在",
    RECEIPT_READ_ONLY: "当前收款单状态不允许修改",
    RECEIPT_NOT_RESUBMITTABLE: "当前收款单不能重新提交",
    RECEIPT_WITHDRAW_FORBIDDEN: "只能撤回本人提交的收款单",
    RECEIPT_NOT_PENDING: "当前收款单不是待审批状态",
    RECEIPT_NOT_APPROVED: "当前收款单尚未审批通过",
    PAYMENT_NOT_FOUND: "合同付款单不存在",
    PAYMENT_READ_ONLY: "当前付款单状态不允许修改",
    PAYMENT_NOT_RESUBMITTABLE: "当前付款单不能重新提交",
    PAYMENT_CONTRACT_INVALID: "付款单关联的合同无效",
    PAYMENT_WITHDRAW_FORBIDDEN: "只能撤回本人提交的付款单",
    PAYMENT_NOT_PENDING_REVIEW: "当前付款单不是待复核状态",
    PAYMENT_NOT_APPROVED: "当前付款单尚未复核通过",
    PAYMENT_WORKFLOW_NOT_RUNNING: "付款流程当前未运行",
    PAYMENT_TASK_NOT_ASSIGNED: "当前付款审批任务未分配给你",
    CASH_DOCUMENT_NOT_FOUND: "收付款单不存在",
    CUSTOMER_EXISTS: "客户名称或编码已存在",
    CUSTOMER_NOT_FOUND: "客户不存在",
    CUSTOMER_IN_USE: "客户正在使用，不能删除",
    CUSTOMER_NOT_ACTIVE: "客户未启用",
    SUPPLIER_EXISTS: "供应商名称或编码已存在",
    SUPPLIER_NOT_FOUND: "供应商不存在",
    SUPPLIER_IN_USE: "供应商正在使用，不能删除",
    SUPPLIER_NOT_ACTIVE: "供应商未启用",
    USER_NOT_FOUND: "人员不存在",
    USER_NOT_ACTIVE: "人员未启用",
    DEPARTMENT_NOT_ACTIVE: "部门未启用",
    DATE_RANGE_INVALID: "开始日期不能晚于结束日期",
    DATE_RANGE_CROSSES_MONTH: "开始日期和结束日期不能跨月",
    INVALID_DATE_RANGE: "日期范围不正确",
    WORKLOG_DATE_OVERLAP: "该人员当天已有工时记录，不能重复填报",
    WORKLOG_QUANTITY_MISMATCH: "工时天数必须等于日期范围内的工作日天数",
    WORKLOG_NO_WORKDAY: "所选日期范围内没有工作日，请重新选择日期",
    WORKLOG_NOT_FOUND: "工时记录不存在",
    WORKLOG_READ_ONLY: "当前工时状态不允许修改",
    WORKLOG_NOT_WITHDRAWABLE: "当前工时不能撤回",
    APPROVAL_NOT_FOUND: "审批任务不存在",
    NOT_APPROVER: "当前账号不是该任务审批人",
    APPROVAL_ALREADY_PROCESSED: "该审批任务已处理",
    VERSION_CONFLICT: "数据已被其他人修改，请刷新后重试",
    PROJECT_EXPENSE_NOT_FOUND: "项目费用单不存在",
    PROJECT_COST_ENTRY_NOT_FOUND: "成本单不存在",
    PROJECT_COST_ENTRY_NOT_PENDING_REVIEW: "当前成本单不是待复核状态",
    PROJECT_COST_ENTRY_NOT_APPROVED: "当前成本单尚未复核通过",
    PROJECT_COST_ENTRY_VERSION_CONFLICT: "成本单已被其他人修改，请刷新后重试",
    EXPENSE_READ_ONLY: "当前费用单状态不允许修改",
    EXPENSE_APPLICANT_ONLY: "只能操作本人提交的费用单",
    EXPENSE_VERSION_CONFLICT: "费用单已被其他人修改，请刷新后重试",
    EXPENSE_NOT_SUBMITTABLE: "当前费用单不能提交",
    EXPENSE_NOT_WITHDRAWABLE: "当前费用单不能撤回",
    DUPLICATE_INVOICE: "发票信息已存在，请勿重复录入",
    COST_REVIEW_FORBIDDEN: "当前账号没有费用复核权限",
    ROLE_CODE_EXISTS: "角色编码已存在",
    ROLE_NOT_FOUND: "角色不存在",
    ROLE_NOT_ACTIVE: "角色未启用",
    BUILTIN_ROLE_LOCKED: "内置角色不能执行该操作",
    INVALID_MENU_ACTION: "菜单操作权限无效，请刷新后重试",
    INVALID_SCOPE_RESOURCE: "数据范围资源无效",
    CONTRACT_ATTACHMENT_STORAGE_INVALID: "合同附件存储目录不可用",
    CASH_ATTACHMENT_STORAGE_INVALID: "收付款附件存储目录不可用",
    EXPENSE_ATTACHMENT_STORAGE_INVALID: "费用附件存储目录不可用",
    CONTRACT_ATTACHMENT_NOT_FOUND: "合同附件不存在",
    CASH_ATTACHMENT_NOT_FOUND: "收付款附件不存在",
    PROJECT_COST_ATTACHMENT_NOT_FOUND: "成本附件不存在",
    CONTRACT_ATTACHMENT_TYPE_NOT_ALLOWED: "合同附件格式不支持",
    CASH_ATTACHMENT_TYPE_NOT_ALLOWED: "收付款附件格式不支持",
    PROJECT_COST_ATTACHMENT_TYPE_NOT_ALLOWED: "成本附件格式不支持",
    CONTRACT_ATTACHMENT_TOO_LARGE: "合同附件超过大小限制",
    CASH_ATTACHMENT_TOO_LARGE: "收付款附件超过大小限制",
    PROJECT_COST_ATTACHMENT_TOO_LARGE: "成本附件超过大小限制",
    CONTRACT_ATTACHMENT_STORAGE_FAILED: "合同附件保存失败",
    CASH_ATTACHMENT_STORAGE_FAILED: "收付款附件保存失败",
    PROJECT_COST_ATTACHMENT_STORAGE_FAILED: "成本附件保存失败",
    CONTRACT_ATTACHMENT_EMPTY: "合同附件为空",
    CASH_ATTACHMENT_EMPTY: "收付款附件为空",
    PROJECT_COST_ATTACHMENT_EMPTY: "成本附件为空",
    CONTRACT_ATTACHMENT_FILE_NOT_FOUND: "合同附件文件不存在",
    CASH_ATTACHMENT_FILE_NOT_FOUND: "收付款附件文件不存在",
    PROJECT_COST_ATTACHMENT_FILE_NOT_FOUND: "成本附件文件不存在",
    CONTRACT_ATTACHMENT_PREVIEW_FAILED: "合同附件预览生成失败",
    CASH_ATTACHMENT_PREVIEW_FAILED: "收付款附件预览生成失败",
    CONTRACT_ATTACHMENT_PREVIEW_UNAVAILABLE: "该附件暂不支持在线预览",
    CASH_ATTACHMENT_PREVIEW_UNAVAILABLE: "该附件暂不支持在线预览",
    NOTIFICATION_POLICY_NOT_FOUND: "通知策略不存在",
    NOTIFICATION_POLICY_DISABLED: "通知策略未启用",
    NOTIFICATION_POLICY_REMIND_TIME_INVALID: "提醒时间格式不正确",
    NOTIFICATION_POLICY_TARGET_IDS_INVALID: "通知范围配置不正确",
    NOTIFICATION_POLICY_SET_INVALID: "通知策略配置不正确",
    NOTIFICATION_NOT_FOUND: "通知记录不存在",
    NOTIFICATION_ALREADY_SENT: "通知已发送，不能重复发送",
    NOTIFICATION_SOURCE_NOT_FOUND: "通知关联业务不存在",
    NOTIFICATION_SOURCE_UNSUPPORTED: "暂不支持打开该通知业务详情",
    NOTIFICATION_RECIPIENT_NOT_FOUND: "通知接收人不存在",
    NOTIFICATION_TASK_NOT_ACTIVE: "关联审批任务已失效",
    NOTIFICATION_TASK_TYPE_CHANGED: "关联审批任务类型已变化，请刷新",
    WORKLOG_FILL_REMINDER_DISABLED: "工时填报提醒未启用",
    WORKLOG_FILL_REMINDER_T1_DISABLED: "工时补填提醒未启用",
    WORKFLOW_NOT_PUBLISHED: "审批流程尚未发布",
    WORKFLOW_CONTEXT_MISSING: "审批流程上下文缺失",
    PROJECT_APPROVER_MISSING: "项目审批人未配置",
    DIRECT_MANAGER_MISSING: "上级领导未配置",
    APPROVAL_POSITION_EMPTY: "审批岗位未配置成员",
    WORKFLOW_HAS_NO_NODES: "审批流程没有可用节点",
    WORKFLOW_NODE_NOT_FOUND: "审批节点不存在",
  } as Record<string, string>)[code] || code;

const validationErrorLabel = (message: string) => {
  if (message.includes("String should have at least 1 character")) {
    return "必填字段不能为空";
  }
  if (message.includes("Field required")) {
    return "请补充必填字段";
  }
  return backendErrorLabel(message);
};

const api = async <T,>(url: string, options?: RequestInit): Promise<T> => {
  const headers = authHeaders(options?.headers);
  if (options?.body instanceof FormData) {
    headers.delete("Content-Type");
  } else {
    headers.set("Content-Type", "application/json");
  }
  const response = await fetch(url, {
    ...options,
    headers,
    credentials: "include",
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    if (response.status === 401 && body.detail === "AUTH_REQUIRED")
      clearAuthOnUnauthorized(response.status);
    const detail = body.detail;
    const readableDetail = Array.isArray(detail)
      ? detail
          .map((item) => validationErrorLabel(item?.msg || item?.message || JSON.stringify(item)))
          .join("；")
      : detail;
    const message =
      typeof readableDetail === "string"
        ? validationErrorLabel(readableDetail)
        : JSON.stringify(readableDetail ?? `请求失败（${response.status}）`);
    throw new Error(message);
  }
  return response.status === 204 ? (undefined as T) : response.json();
};

const reportUrl = () => {
  const params = new URLSearchParams({
    period_start: reportPeriodStart.value,
    period_end: reportPeriodEnd.value,
  });
  if (reportDepartment.value)
    params.set("department_name", reportDepartment.value);
  if (reportUserId.value) params.set("user_id", String(reportUserId.value));
  if (reportProjectId.value)
    params.set("project_id", String(reportProjectId.value));
  if (reportWorkType.value) params.set("work_type", reportWorkType.value);
  if (reportStatus.value) params.set("status", reportStatus.value);
  return `/api/v1/reports/workload?${params.toString()}`;
};

const reportExportUrl = () => {
  const params = new URLSearchParams({
    period_start: reportPeriodStart.value,
    period_end: reportPeriodEnd.value,
  });
  if (reportDepartment.value)
    params.set("department_name", reportDepartment.value);
  if (reportUserId.value) params.set("user_id", String(reportUserId.value));
  if (reportProjectId.value)
    params.set("project_id", String(reportProjectId.value));
  if (reportWorkType.value) params.set("work_type", reportWorkType.value);
  if (reportStatus.value) params.set("status", reportStatus.value);
  return `/api/v1/reports/workload/export?${params.toString()}`;
};

const loadReport = async () => {
  if (reportPeriodStart.value > reportPeriodEnd.value) {
    errorMessage.value = "报表开始日期不能晚于结束日期";
    return;
  }
  try {
    report.value = await api<Report>(reportUrl());
    errorMessage.value = "";
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "报表加载失败";
  }
};

const exportReport = async () => {
  if (reportPeriodStart.value > reportPeriodEnd.value) {
    errorMessage.value = "报表开始日期不能晚于结束日期";
    return;
  }
  try {
    exportReadyUrl.value = "";
    const response = await fetch(reportExportUrl(), {
      headers: authHeaders(),
      credentials: "include",
    });
    if (!response.ok) {
      clearAuthOnUnauthorized(response.status);
      const body = await response.json().catch(() => ({}));
      throw new Error(body.detail || `导出失败（${response.status}）`);
    }
    const blob = await response.blob();
    const disposition = response.headers.get("Content-Disposition") || "";
    const filename =
      disposition.match(/filename="?([^";]+)"?/)?.[1] ||
      `xinye-worklog-details-${reportPeriodStart.value}-${reportPeriodEnd.value}.csv`;
    const objectUrl = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = objectUrl;
    anchor.download = decodeURIComponent(filename);
    anchor.style.display = "none";
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
    exportReadyUrl.value = reportExportUrl();
    successMessage.value =
      "明细文件已生成，若飞书未弹出下载，请查看飞书浏览器的下载列表";
  } catch (error) {
    exportReadyUrl.value = "";
    errorMessage.value =
      error instanceof Error ? error.message : "明细导出失败";
  }
};

const disposeCharts = () => {
  while (chartInstances.length) chartInstances.pop()?.dispose();
};

const renderCharts = async () => {
  await nextTick();
  disposeCharts();
  if (page.value !== "reports" || !report.value) return;
  const chartText = "#344054";
  const chartMuted = "#667085";
  const grid = { left: 12, right: 18, top: 24, bottom: 30, containLabel: true };
  const unit = "DAY";
  const unitName = "天";
  const rowsForUnit = (key: string) =>
    (report.value?.breakdowns[key] || []).filter((row) => row.unit === unit);
  const makeChart = (element: HTMLElement | null, option: EChartsOption) => {
    if (!element) return;
    element.innerHTML = "";
    const chart = init(element);
    chart.setOption(option);
    chartInstances.push(chart);
  };
  const projectStageShareRows = rowsForUnit("by_stage_unit").slice(0, 10);
  const projectStageTotal = projectStageShareRows.reduce(
    (sum, row) => sum + Number(row.quantity || 0),
    0,
  );
  makeChart(projectStageShareChartEl.value, {
    color: ["#0f766e", "#3a6ea5", "#1f8a5b", "#d88918", "#8b6ccf", "#8aa09b", "#c94a3a"],
    tooltip: {
      trigger: "item",
      formatter: "{b}: {c} 天（{d}%）",
    },
    legend: {
      type: "scroll",
      bottom: 0,
      textStyle: { color: chartMuted },
    },
    series: [
      {
        name: "项目阶段",
        type: "pie",
        radius: ["44%", "72%"],
        center: ["50%", "43%"],
        avoidLabelOverlap: true,
        label: {
          color: chartText,
          formatter: (params: { name?: string; value?: number; percent?: number }) =>
            Number(params.percent || 0) >= 6
              ? `${params.name}\n${params.value || 0} 天`
              : "",
        },
        data: projectStageShareRows.map((row) => ({
          name: row.name,
          value: row.quantity,
        })),
      },
    ],
    graphic: projectStageTotal
      ? [
          {
            type: "text",
            left: "center",
            top: "37%",
            style: {
              text: `${Number(projectStageTotal.toFixed(1))}天`,
              fill: chartText,
              fontSize: 24,
              fontWeight: 800,
              textAlign: "center",
            },
          },
          {
            type: "text",
            left: "center",
            top: "47%",
            style: {
              text: "项目工时",
              fill: chartMuted,
              fontSize: 12,
              textAlign: "center",
            },
          },
        ]
      : [],
  });
  const projectKindRows = rowsForUnit("by_project_kind_unit");
  makeChart(projectKindChartEl.value, {
    color: ["#0f766e", "#d88918"],
    tooltip: { trigger: "item", formatter: "{b}: {c} 天（{d}%）" },
    legend: { bottom: 0, textStyle: { color: chartMuted } },
    series: [
      {
        type: "pie",
        radius: ["46%", "72%"],
        center: ["50%", "43%"],
        label: { color: chartText, formatter: "{b}\n{d}%" },
        data: projectKindRows.map((row) => ({ name: row.name, value: row.quantity })),
      },
    ],
  });
  const projectRows = rowsForUnit("by_project_unit").slice(0, 10);
  const projectNames = projectRows.map((row) => row.name).reverse();
  const budgetRows = (report.value?.breakdowns.by_project_budget_actual || [])
    .slice(0, 10)
    .reverse();
  makeChart(budgetActualChartEl.value, {
    color: ["#0f766e"],
    tooltip: { trigger: "axis" },
    legend: {
      data: ["已发生人天"],
      bottom: 0,
      textStyle: { color: chartMuted },
    },
    grid: { left: 12, right: 18, top: 24, bottom: 48, containLabel: true },
    xAxis: {
      type: "value",
      name: "天",
      nameTextStyle: { color: chartMuted },
      axisLabel: { color: chartMuted },
      splitLine: { lineStyle: { color: "#e4e7ec" } },
    },
    yAxis: {
      type: "category",
      data: budgetRows.map((row) => row.name),
      axisLabel: { color: chartText, width: 150, overflow: "truncate" },
    },
    series: [
      {
        name: "已发生人天",
        type: "bar",
        data: budgetRows.map((row) => row.actual_days || 0),
        barMaxWidth: 14,
      },
    ],
  });
  const costBudgetRows = (
    report.value?.breakdowns.by_project_budget_actual || []
  )
    .filter((row) => (row.budget_cost || 0) > 0 || (row.actual_cost || 0) > 0)
    .slice(0, 10)
    .reverse();
  makeChart(costBudgetActualChartEl.value, {
    color: ["#98a2b3", "#d97706"],
    tooltip: {
      trigger: "axis",
      valueFormatter: (value: number) =>
        `¥${Number(value).toLocaleString("zh-CN", { minimumFractionDigits: 2 })}`,
    },
    legend: {
      data: ["成本预算", "实际人工成本"],
      bottom: 0,
      textStyle: { color: chartMuted },
    },
    grid: { left: 12, right: 24, top: 24, bottom: 48, containLabel: true },
    xAxis: {
      type: "value",
      name: "元",
      nameTextStyle: { color: chartMuted },
      axisLabel: { color: chartMuted },
      splitLine: { lineStyle: { color: "#e4e7ec" } },
    },
    yAxis: {
      type: "category",
      data: costBudgetRows.map((row) => row.name),
      axisLabel: { color: chartText, width: 150, overflow: "truncate" },
    },
    series: [
      {
        name: "成本预算",
        type: "bar",
        data: costBudgetRows.map((row) => row.budget_cost || 0),
        barMaxWidth: 14,
      },
      {
        name: "实际人工成本",
        type: "bar",
        data: costBudgetRows.map((row) => row.actual_cost || 0),
        barMaxWidth: 14,
      },
    ],
  });
  const projectCostRows = (report.value?.breakdowns.by_project_cost || [])
    .slice(0, 10)
    .reverse();
  makeChart(projectCostChartEl.value, {
    color: ["#d97706"],
    tooltip: {
      trigger: "axis",
      valueFormatter: (value: number) =>
        `¥${Number(value).toLocaleString("zh-CN", { minimumFractionDigits: 2 })}`,
    },
    grid,
    xAxis: {
      type: "value",
      axisLabel: { color: chartMuted },
      splitLine: { lineStyle: { color: "#e4e7ec" } },
    },
    yAxis: {
      type: "category",
      data: projectCostRows.map((row) => row.name),
      axisLabel: { color: chartText, width: 150, overflow: "truncate" },
    },
    series: [
      {
        name: "实际人工成本",
        type: "bar",
        data: projectCostRows.map((row) => row.quantity),
        barMaxWidth: 18,
        label: {
          show: true,
          position: "right",
          color: chartText,
          formatter: (params: { value?: number }) =>
            `¥${Number(params.value || 0).toLocaleString("zh-CN")}`,
        },
      },
    ],
  });
  const departmentCostRows = (report.value?.breakdowns.by_department_cost || [])
    .slice(0, 10)
    .reverse();
  makeChart(departmentCostChartEl.value, {
    color: ["#3266b8"],
    tooltip: {
      trigger: "axis",
      valueFormatter: (value: number) =>
        `¥${Number(value).toLocaleString("zh-CN", { minimumFractionDigits: 2 })}`,
    },
    grid,
    xAxis: {
      type: "value",
      axisLabel: { color: chartMuted },
      splitLine: { lineStyle: { color: "#e4e7ec" } },
    },
    yAxis: {
      type: "category",
      data: departmentCostRows.map((row) => row.name),
      axisLabel: { color: chartText },
    },
    series: [
      {
        name: "实际人工成本",
        type: "bar",
        data: departmentCostRows.map((row) => row.quantity),
        barMaxWidth: 20,
        label: {
          show: true,
          position: "right",
          color: chartText,
          formatter: (params: { value?: number }) =>
            `¥${Number(params.value || 0).toLocaleString("zh-CN")}`,
        },
      },
    ],
  });
  const departmentRows = rowsForUnit("by_department_unit").slice(0, 10);
  makeChart(departmentChartEl.value, {
    color: ["#0f766e"],
    tooltip: { trigger: "axis" },
    grid,
    xAxis: {
      type: "value",
      axisLabel: { color: chartMuted },
      splitLine: { lineStyle: { color: "#e4e7ec" } },
    },
    yAxis: {
      type: "category",
      data: departmentRows.map((row) => row.name).reverse(),
      axisLabel: { color: chartText },
    },
    series: [
      {
        name: unitName,
        type: "bar",
        data: departmentRows.map((row) => row.quantity).reverse(),
        barMaxWidth: 24,
        label: { show: true, position: "right", color: chartText },
      },
    ],
  });
  const trendRows = rowsForUnit("by_day_unit").sort((a, b) =>
    a.name.localeCompare(b.name),
  );
  makeChart(trendChartEl.value, {
    color: ["#3266b8"],
    tooltip: { trigger: "axis" },
    grid: { left: 12, right: 16, top: 24, bottom: 36, containLabel: true },
    xAxis: {
      type: "category",
      data: trendRows.map((row) => row.name.slice(5)),
      axisLabel: { color: chartMuted, rotate: trendRows.length > 8 ? 30 : 0 },
    },
    yAxis: {
      type: "value",
      name: unitName,
      nameTextStyle: { color: chartMuted },
      axisLabel: { color: chartMuted },
      splitLine: { lineStyle: { color: "#e4e7ec" } },
    },
    series: [
      {
        name: unitName,
        type: "line",
        data: trendRows.map((row) => row.quantity),
        smooth: true,
        symbolSize: 7,
        lineStyle: { width: 3 },
        itemStyle: { color: "#3266b8" },
        areaStyle: { color: "#e8f0fb" },
        label: { show: false },
      },
    ],
  });
  makeChart(projectChartEl.value, {
    color: ["#0f766e"],
    tooltip: { trigger: "axis" },
    legend: { data: [unitName], bottom: 0, textStyle: { color: chartMuted } },
    grid,
    xAxis: {
      type: "value",
      axisLabel: { color: chartMuted },
      splitLine: { lineStyle: { color: "#e4e7ec" } },
    },
    yAxis: {
      type: "category",
      data: projectNames,
      axisLabel: { color: chartText, width: 150, overflow: "truncate" },
    },
    series: [
      {
        name: unitName,
        type: "bar",
        data: projectRows.map((row) => row.quantity).reverse(),
        barMaxWidth: 18,
        label: { show: true, position: "right", color: chartText },
      },
    ],
  });
  const userRows = rowsForUnit("by_user_unit").slice(0, 8);
  makeChart(userChartEl.value, {
    color: [
      "#2563eb",
      "#0f766e",
      "#d97706",
      "#7c3aed",
      "#15803d",
      "#dc2626",
      "#0891b2",
      "#64748b",
    ],
    tooltip: { trigger: "item", formatter: "{b}: {c}" },
    legend: { show: false },
    grid,
    xAxis: {
      type: "value",
      axisLabel: { color: chartMuted },
      splitLine: { lineStyle: { color: "#e4e7ec" } },
    },
    yAxis: {
      type: "category",
      data: userRows.map((row) => row.name).reverse(),
      axisLabel: { color: chartText },
    },
    series: [
      {
        name: unitName,
        type: "bar",
        data: userRows.map((row) => row.quantity).reverse(),
        barMaxWidth: 18,
        label: { show: true, position: "right", color: chartText },
      },
    ],
  });
  const stageRows = rowsForUnit("by_stage_unit").slice(0, 10).reverse();
  makeChart(stageChartEl.value, {
    color: ["#0891b2"],
    tooltip: { trigger: "axis" },
    legend: { show: false },
    grid,
    xAxis: {
      type: "category",
      data: stageRows.map((row) => row.name),
      axisLabel: { color: chartText, rotate: stageRows.length > 5 ? 24 : 0 },
    },
    yAxis: {
      type: "value",
      name: unitName,
      nameTextStyle: { color: chartMuted },
      axisLabel: { color: chartMuted },
      splitLine: { lineStyle: { color: "#e4e7ec" } },
    },
    series: [
      {
        name: unitName,
        type: "bar",
        data: stageRows.map((row) => row.quantity),
        barMaxWidth: 28,
        itemStyle: { borderRadius: [6, 6, 0, 0] },
        label: { show: true, position: "top", color: chartText },
      },
    ],
  });
  const statusRows = report.value?.breakdowns.approval_status || [];
  makeChart(statusChartEl.value, {
    color: ["#12b76a", "#f79009", "#f04438", "#98a2b3"],
    tooltip: { trigger: "item", formatter: "{b}: {c}（{d}%）" },
    legend: { bottom: 0, textStyle: { color: chartMuted } },
    series: [
      {
        type: "pie",
        radius: ["42%", "70%"],
        center: ["50%", "45%"],
        label: { color: chartText, formatter: "{b}: {d}%" },
        data: statusRows.map((row) => ({
          name: statusLabel(row.name),
          value: row.quantity,
        })),
      },
    ],
  });
  const projectStageRows = rowsForUnit("by_project_stage_unit");
  const projectStageProjectTotals = new Map<string, number>();
  for (const row of projectStageRows) {
    projectStageProjectTotals.set(
      row.name,
      (projectStageProjectTotals.get(row.name) || 0) + Number(row.quantity || 0),
    );
  }
  const stackedProjects = [...projectStageProjectTotals.entries()]
    .sort((left, right) => right[1] - left[1])
    .slice(0, 10)
    .reverse()
    .map(([name]) => name);
  const stageNames = [
    ...new Set(
      projectStageRows
        .map((row) => row.stage)
        .filter((stage): stage is string => Boolean(stage)),
    ),
  ];
  const stageValue = (projectName: string, stage: string) =>
    projectStageRows.find(
      (row) => row.name === projectName && row.stage === stage,
    )?.quantity || 0;
  makeChart(projectStageChartEl.value, {
    color: [
      "#12b76a",
      "#2e90fa",
      "#7f56d9",
      "#f79009",
      "#f04438",
      "#06aed4",
      "#98a2b3",
    ],
    tooltip: {
      trigger: "axis",
      axisPointer: { type: "shadow" },
      formatter: (params: unknown) =>
        Array.isArray(params)
          ? `${(params[0] as { axisValue?: string }).axisValue}<br>${(
              params as Array<{ axisValue?: string; seriesName?: string; value?: number }>
            )
              .filter((item) => Number(item.value) > 0)
              .map((item) => {
                const projectName = item.axisValue || "";
                const stageName = item.seriesName || "";
                const days = stageValue(projectName, stageName);
                return `${stageName}: ${item.value}%（实际 ${Number(days.toFixed(2))} ${unitName}）`;
              })
              .join("<br>")}`
          : "",
    },
    legend: { type: "scroll", top: 0, textStyle: { color: chartMuted } },
    grid: { left: 12, right: 18, top: 44, bottom: 62, containLabel: true },
    xAxis: {
      type: "category",
      data: stackedProjects,
      axisLabel: {
        color: chartText,
        rotate: 28,
        width: 90,
        overflow: "truncate",
      },
    },
    yAxis: {
      type: "value",
      max: 100,
      axisLabel: { color: chartMuted, formatter: "{value}%" },
      splitLine: { lineStyle: { color: "#e4e7ec" } },
    },
    series: stageNames.map((stage) => ({
      name: stage,
      type: "bar",
      stack: "share",
      barMaxWidth: 28,
      data: stackedProjects.map((projectName) => {
        const total = projectStageProjectTotals.get(projectName) || 0;
        return total
          ? Number(((stageValue(projectName, stage) / total) * 100).toFixed(1))
          : 0;
      }),
      label: {
        show: true,
        position: "inside",
        formatter: (params: { value?: number }) =>
          Number(params.value) >= 8 ? `${params.value}%` : "",
      },
    })),
  });
  const workTypeRows = rowsForUnit("by_work_type_unit");
  makeChart(workTypeChartEl.value, {
    color: ["#7f56d9"],
    tooltip: { trigger: "axis" },
    legend: { show: false },
    grid,
    xAxis: {
      type: "value",
      axisLabel: { color: chartMuted },
      splitLine: { lineStyle: { color: "#e4e7ec" } },
    },
    yAxis: {
      type: "category",
      data: workTypeRows.map((row) => reportTypeLabel(row.name)).reverse(),
      axisLabel: { color: chartText },
    },
    series: [
      {
        name: unitName,
        type: "bar",
        data: workTypeRows.map((row) => row.quantity).reverse(),
        barMaxWidth: 22,
        itemStyle: { borderRadius: [0, 6, 6, 0] },
        label: { show: true, position: "right", color: chartText },
      },
    ],
  });
};

const resizeCharts = () => chartInstances.forEach((chart) => chart.resize());

watch(
  [report, page],
  () => {
    if (page.value === "reports") renderCharts();
  },
  { deep: true },
);
watch(
  [projectBoardRows, projectBoardInsightsData, boardLoading, page, authLoading],
  () => {
    // 看板从加载态切换到内容态后再初始化图表，避免首次进入时 refs 仍为空。
    if (
      page.value === "projectBoard" &&
      !boardLoading.value &&
      !authLoading.value &&
      !authRequired.value
    ) {
      void renderBoardCharts();
    }
  },
  { deep: true },
);
watch(
  [
    projectFormOpen,
    adminWorklogFormOpen,
    adminPermissionFormOpen,
    configurationFormOpen,
    rbacRoleFormOpen,
    rbacUserRoleFormOpen,
    rbacEffectiveOpen,
    integrationPolicyEditOpen,
    projectMembersModalOpen,
    organizationPickerOpen,
    projectBudgetModalOpen,
  ],
  ([
    projectOpen,
    worklogOpen,
    permissionOpen,
    configurationOpen,
    rbacRoleOpen,
    rbacUserRoleOpen,
    rbacEffectiveDialogOpen,
    integrationPolicyOpen,
    projectMembersOpen,
    organizationPickerDialogOpen,
    projectBudgetOpen,
  ]) => {
    document.body.style.overflow =
      projectOpen ||
      worklogOpen ||
      permissionOpen ||
      configurationOpen ||
      rbacRoleOpen ||
      rbacUserRoleOpen ||
      rbacEffectiveDialogOpen ||
      integrationPolicyOpen ||
      projectMembersOpen ||
      organizationPickerDialogOpen ||
      projectBudgetOpen
        ? "hidden"
        : "";
  },
);
watch(
  () => form.work_type,
  (workType) => {
    const requiredCategory = requiredProjectCategoryForWorkType(workType);
    if (requiredCategory) form.project_type = requiredCategory;
    if (!isProjectWorkType(workType)) {
      form.project_id = 0;
      form.stage =
        activeConfigOptions("project_stage").find((option) => option.value === "管理")?.value ||
        activeConfigOptions("project_stage")[0]?.value ||
        "管理";
      projectPickerOpen.value = false;
      worklogProjectOptions.value = [];
      return;
    }
    if (page.value === "editor") void loadWorklogProjectOptions(workType);
  },
);
watch(
  () => form.project_type,
  () => {
    if (
      form.project_id &&
      !fillableProjects.value.some(
        (project) => project.id === Number(form.project_id),
      )
    )
      form.project_id = 0;
  },
);
// 项目大类切换后，原先选中的小类可能不再属于该大类，需按新大类重新校验。
watch(
  () => projectForm.project_type,
  (major) => {
    if (
      projectForm.project_sub_category &&
      !projectSubCategoryOptions(major).some(
        (option) => option.value === projectForm.project_sub_category,
      )
    ) {
      projectForm.project_sub_category = null;
    }
  },
);
/* 列表筛选的大类变化时，清掉不属于新大类的小类条件 */
watch(projectFilterType, (major) => {
  if (
    projectFilterSubCategory.value &&
    !projectSubCategoryOptions(major).some(
      (option) => option.value === projectFilterSubCategory.value,
    )
  ) {
    projectFilterSubCategory.value = "";
  }
});
onBeforeUnmount(() => {
  document.body.style.overflow = "";
  disposeCharts();
  if (attachmentPreviewUrl.value) URL.revokeObjectURL(attachmentPreviewUrl.value);
  window.removeEventListener("resize", resizeCharts);
  document.removeEventListener("click", closeProjectPicker);
  document.removeEventListener("click", closeProjectActionMenu);
  window.removeEventListener("focus", refreshWorklogStatus);
  if (clockTimer) window.clearInterval(clockTimer);
  if (statusRefreshTimer) window.clearInterval(statusRefreshTimer);
});

const refresh = async () => {
  if (authRequired.value) return;
  loading.value = true;
  errorMessage.value = "";
  try {
    const me = await api<DemoUser>("/api/v1/me");
    user.value = me;
    if (authMode.value === "app") activeUserId.value = me.id;
    const [
      users,
      departmentList,
      projectList,
      customerList,
      supplierList,
      worklogList,
      approvals,
      processed,
      workbench,
      calendar,
      optionCatalog,
      workCalendar,
      classificationCatalogResult,
    ] = await Promise.all([
      api<DemoUser[]>("/api/v1/org/users?active_only=true"),
      api<OrgDepartment[]>("/api/v1/org/departments?active_only=true"),
      api<Project[]>("/api/v1/projects"),
      api<Customer[]>("/api/v1/customers?active_only=true"),
      api<Supplier[]>("/api/v1/suppliers?active_only=true"),
      api<{ items: Worklog[] }>("/api/v1/worklogs"),
      canAction("approvals", "VIEW")
        ? api<ApprovalTask[]>("/api/v1/approvals/pending")
        : Promise.resolve([]),
      canAction("approvals", "VIEW")
        ? api<ApprovalTask[]>("/api/v1/approvals/processed")
        : Promise.resolve([]),
      api<WorkbenchOverview>("/api/v1/workbench/overview"),
      api<WorklogCalendar>(`/api/v1/worklogs/calendar?month=${worklogCalendarMonth.value}`),
      api<ConfigCatalog>("/api/v1/config/options"),
      api<{ items: WorkCalendarDay[] }>(
        `/api/v1/work-calendar?start=${new Date().getFullYear() - 1}-01-01&end=${new Date().getFullYear() + 1}-12-31`,
      ),
      api<ClassificationCatalog>("/api/v1/config/classifications").catch(
        () => null,
      ),
    ]);
    demoUsers.value = users;
    departments.value = departmentList;
    projects.value = projectList;
    customers.value = customerList;
    suppliers.value = supplierList;
    worklogs.value = worklogList.items;
    pendingApprovals.value = approvals;
    processedApprovals.value = processed;
    workbenchOverview.value = workbench;
    worklogCalendar.value = calendar;
    configOptions.value = optionCatalog.options;
    workCalendarOverrides.value = Object.fromEntries(
      workCalendar.items.map((item) => [item.calendar_date, item]),
    );
    if (classificationCatalogResult) {
      classificationCatalog.value = classificationCatalogResult;
    }
    const [reportResult, healthResult] = await Promise.allSettled([
      api<Report>(reportUrl()),
      api<IntegrationHealth>("/api/v1/integrations/health"),
    ]);
    if (reportResult.status === "fulfilled") {
      report.value = reportResult.value;
    } else {
      errorMessage.value =
        reportResult.reason instanceof Error
          ? `工时看板加载失败：${reportResult.reason.message}`
          : "工时看板加载失败";
    }
    if (healthResult.status === "fulfilled")
      integrationHealth.value = healthResult.value;
    if (canManage("integrations")) await refreshIntegrationOverview();
    if (
      !fillableProjects.value.some((item) => item.id === form.project_id) &&
      fillableProjects.value[0]
    )
      form.project_id = fillableProjects.value[0].id;
    const managementRefreshes: Promise<unknown>[] = [];
    if (canManage("worklogs")) managementRefreshes.push(refreshAdminWorklogs());
    if (canManage("admins"))
      managementRefreshes.push(refreshAdminPermissions());
    if (canManage("configuration"))
      managementRefreshes.push(refreshAdminConfiguration());
    await Promise.all(managementRefreshes);
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "数据加载失败";
  } finally {
    loading.value = false;
  }
};

const refreshWorklogCalendar = async () => {
  if (authRequired.value) return;
  worklogCalendarLoading.value = true;
  try {
    worklogCalendar.value = await api<WorklogCalendar>(
      `/api/v1/worklogs/calendar?month=${worklogCalendarMonth.value}`,
    );
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "工时日历加载失败";
  } finally {
    worklogCalendarLoading.value = false;
  }
};

const refreshWorklogStatus = async () => {
  if (
    authRequired.value ||
    statusRefreshBusy ||
    !["workbench", "worklogs", "detail", "approvals", "approvalDetail"].includes(page.value)
  )
    return;
  statusRefreshBusy = true;
  try {
    const [worklogList, approvals, processed] = await Promise.all([
      api<{ items: Worklog[] }>("/api/v1/worklogs"),
      canAction("approvals", "VIEW")
        ? api<ApprovalTask[]>("/api/v1/approvals/pending")
        : Promise.resolve([]),
      canAction("approvals", "VIEW")
        ? api<ApprovalTask[]>("/api/v1/approvals/processed")
        : Promise.resolve([]),
    ]);
    worklogs.value = worklogList.items;
    pendingApprovals.value = approvals;
    processedApprovals.value = processed;
    selectedApprovalIds.value = selectedApprovalIds.value.filter((id) =>
      approvals.some((task) => task.id === id),
    );
    if (page.value === "workbench") {
      worklogCalendar.value = await api<WorklogCalendar>(
        `/api/v1/worklogs/calendar?month=${worklogCalendarMonth.value}`,
      );
    }
    if (page.value === "detail" && selectedTask.value) {
      selectedTask.value = await api<ApprovalTask>(
        `/api/v1/worklogs/${selectedTask.value.worklog_id}/approval`,
      );
    }
    statusSyncedAt.value = applicationTime();
  } catch {
    // 后台轮询失败不打断当前页面；下一次轮询或手动刷新继续尝试。
  } finally {
    statusRefreshBusy = false;
  }
};

const startStatusPolling = () => {
  if (statusRefreshTimer) return;
  statusRefreshTimer = window.setInterval(() => {
    void refreshWorklogStatus();
  }, 30000);
  window.addEventListener("focus", refreshWorklogStatus);
};

const switchUser = async () => {
  page.value = "workbench";
  selectedTask.value = null;
  approvalTab.value = "pending";
  await refresh();
};
const requestFeishuAuthCode = () =>
  new Promise<string>((resolve, reject) => {
    type FeishuBrowser = typeof window & {
      tt?: {
        requestAccess?: (options: {
          scopeList: string[];
          appID: string;
          success: (result: { code?: string }) => void;
          fail: (error: unknown) => void;
        }) => void;
        requestAuthCode?: (options: {
          appId: string;
          success: (result: { code?: string }) => void;
          fail: (error: unknown) => void;
        }) => void;
      };
      h5sdk?: { ready?: (callback: () => void) => void };
    };
    const browser = window as FeishuBrowser;
    let timeout: ReturnType<typeof setTimeout> | undefined;
    const finishResolve = (code: string) => {
      if (timeout) clearTimeout(timeout);
      resolve(code);
    };
    const finishReject = (message: string) => {
      if (timeout) clearTimeout(timeout);
      reject(new Error(message));
    };
    const describeFailure = (error: unknown) => {
      if (typeof error === "string") return error;
      if (error && typeof error === "object") {
        const detail = error as {
          errMsg?: unknown;
          errorMessage?: unknown;
          errorCode?: unknown;
          errno?: unknown;
          errCode?: unknown;
          code?: unknown;
        };
        const message = [detail.errMsg, detail.errorMessage].find(
          (value) => typeof value === "string" && value.trim(),
        );
        const code = [
          detail.errno,
          detail.errorCode,
          detail.errCode,
          detail.code,
        ].find(
          (value) => typeof value === "string" || typeof value === "number",
        );
        if (message || code)
          return [message, code ? `错误码 ${code}` : ""]
            .filter(Boolean)
            .join("，");
        try {
          return JSON.stringify(error);
        } catch {
          return "";
        }
      }
      return "";
    };
    if (!authAppId.value) {
      reject(new Error("飞书应用未配置，请联系系统管理员"));
      return;
    }
    const finishFailure = (error: unknown) => {
      const detail = describeFailure(error);
      finishReject(
        detail
          ? `飞书授权失败：${detail}`
          : "飞书授权失败，请检查应用是否已启用并重新打开页面",
      );
    };
    // 授权 SDK 某些版本可能既不回调 success 也不回调 fail，避免页面无限停留在加载状态。
    timeout = setTimeout(
      () =>
        finishReject(
          "飞书授权组件无响应，请关闭当前页面后从飞书重新打开",
        ),
      8000,
    );
    const requestAccessCode = (standardFailure = "") => {
      if (!browser.tt?.requestAccess) {
        finishReject(
          "飞书授权组件未加载，请在飞书客户端内打开系统；如果已在飞书内打开，请刷新页面重试",
        );
        return;
      }
      try {
        browser.tt.requestAccess({
          scopeList: [],
          appID: authAppId.value,
          success: (result) =>
            result.code
              ? finishResolve(result.code)
              : finishReject("飞书未返回授权码，请刷新后重试"),
          fail: (error) => {
            const detail = describeFailure(error);
            if (standardFailure) {
              finishReject(
                `标准授权失败：${standardFailure}；兼容授权失败：${detail || "请检查应用配置并重新打开页面"}`,
              );
            } else {
              finishFailure(error);
            }
          },
        });
      } catch {
        finishReject("无法打开飞书授权，请刷新页面后重试");
      }
    };
    const requestCode = () => {
      // requestAuthCode 是飞书 H5 应用登录的标准接口，优先使用它。
      // requestAccess 只作为旧版客户端未提供标准接口时的兼容路径。
      if (!browser.tt?.requestAuthCode) {
        requestAccessCode();
        return;
      }
      try {
        browser.tt.requestAuthCode({
          appId: authAppId.value,
          success: (result) =>
            result.code
              ? finishResolve(result.code)
              : finishReject("飞书未返回授权码，请刷新后重试"),
          fail: (error) => {
            const detail = describeFailure(error);
            const errno =
              error && typeof error === "object"
                ? (error as { errno?: unknown }).errno
                : undefined;
            const errorText = `${errno ?? ""} ${detail}`;
            if (
              errno === 103 ||
              errno === "103" ||
              /(?:^|\D)103(?:\D|$)/.test(errorText)
            ) {
              requestAccessCode();
            } else {
              finishFailure(error);
            }
          },
        });
      } catch {
        finishReject("无法打开飞书授权，请刷新页面后重试");
      }
    };
    let requestStarted = false;
    const startRequestCode = () => {
      if (requestStarted) return;
      requestStarted = true;
      requestCode();
    };
    if (browser.tt?.requestAuthCode || browser.tt?.requestAccess) {
      // 飞书容器已经注入授权方法时直接调用，避免等待 ready 回调。
      startRequestCode();
    } else if (browser.h5sdk?.ready) {
      // 某些客户端 ready 不回调，但 tt 方法已注入；短暂等待后直接启动一次授权。
      const readyFallback = setTimeout(() => {
        if (browser.tt?.requestAuthCode || browser.tt?.requestAccess)
          startRequestCode();
      }, 1500);
      try {
        browser.h5sdk.ready(() => {
          clearTimeout(readyFallback);
          startRequestCode();
        });
      } catch {
        clearTimeout(readyFallback);
        finishReject("飞书授权组件初始化失败，请关闭当前页面后重新打开");
      }
    } else startRequestCode();
  });
const loginWithFeishu = async () => {
  loading.value = true;
  errorMessage.value = "";
  try {
    const code = await requestFeishuAuthCode();
    const result = await api<{
      ok: boolean;
      access_token: string;
      expires_in: number;
    }>("/api/v1/auth/feishu/exchange", {
      method: "POST",
      body: JSON.stringify({ code }),
    });
    storeAuthToken(result.access_token);
    authRequired.value = false;
    await refresh();
    await loadRequestedPage();
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "飞书登录失败";
  } finally {
    loading.value = false;
  }
};
const logout = async () => {
  try {
    await api<{ ok: boolean }>("/api/v1/auth/logout", { method: "POST" });
  } finally {
    storeAuthToken("");
    authRequired.value = true;
    page.value = "workbench";
    selectedTask.value = null;
  }
};
const go = (target: Page) => {
  const permissionByPage: Partial<Record<Page, ManagementPermission>> = {
    projects: "projects",
    projectDetail: "projects",
    projectContracts: "contracts",
    contractDetail: "contracts",
    projectReceipts: "receipts",
    projectPayments: "payments",
    receiptLedger: "receipt_ledger",
    paymentPlans: "payment_plan",
    businessAnalysis: "business_analysis",
    expenseContractAnalysis: "contracts",
    projectExpenses: "project_expenses",
    laborCosts: "labor_costs",
    expenseDetail: "project_expenses",
    costReview: "cost_review",
    projectBoard: "project_board",
    suppliers: "counterparties",
    customers: "counterparties",
    monthlyWorklogLedger: "worklogs",
    adminWorklogs: "worklogs",
    integrations: "integrations",
    adminPermissions: "admins",
    approvalPositions: "approval_positions",
    configuration: "configuration",
  };
  const requiredPermission = permissionByPage[target];
  if (requiredPermission && !canManage(requiredPermission)) {
    const label =
      permissionLabels.find((item) => item.key === requiredPermission)?.label ||
      "该管理功能";
    errorMessage.value = `你没有${label}权限`;
    return;
  }
  mobileManagementOpen.value = false;
  page.value = target;
  window.scrollTo(0, 0);
  errorMessage.value = "";
  successMessage.value = "";
  if (["workbench", "worklogs"].includes(target)) void refreshWorklogStatus();
  if (target === "monthlyWorklogLedger") void refreshMonthlyLedger();
  if (target === "adminWorklogs") void refreshAdminWorklogs();
  if (target === "adminPermissions") void refreshAdminPermissions();
  if (target === "projects") void refreshProjectPage();
  if (target === "customers") void refreshCustomers();
  if (target === "suppliers") void refreshSuppliers();
  if (target === "projectContracts") void refreshContracts();
  if (target === "projectReceipts") {
    receiptTab.value = canManage("cash_approval") ? "pending" : "all";
    void refreshReceipts();
  }
  if (target === "projectPayments") {
    paymentTab.value = canManage("cash_approval") ? "pending" : "all";
    void refreshPayments();
  }
  if (target === "receiptLedger") void refreshReceiptLedger();
  if (target === "paymentPlans") void refreshPaymentPlans();
  if (target === "businessAnalysis") void refreshBusinessAnalysis();
  if (target === "expenseContractAnalysis") void refreshExpenseContractAnalysis();
  if (target === "projectExpenses" || target === "laborCosts") {
    void refreshProjectExpenses();
  }
  if (target === "costReview") void refreshCostReview();
  if (target === "approvalPositions") void refreshApprovalPositions();
  if (target === "projectBoard") void refreshProjectBoard();
  if (target === "projectDetail") void refreshProjectFinance();
};
const refreshCustomers = async () => {
  if (!canManage("counterparties")) return;
  counterpartiesLoading.value = true;
  try {
    customers.value = await api<Customer[]>("/api/v1/customers?active_only=false");
  } finally {
    counterpartiesLoading.value = false;
  }
};
const refreshSuppliers = async () => {
  if (!canManage("counterparties")) return;
  counterpartiesLoading.value = true;
  try {
    suppliers.value = await api<Supplier[]>("/api/v1/suppliers?active_only=false");
  } finally {
    counterpartiesLoading.value = false;
  }
};
const importResourceLabel = (resource: ImportResource) =>
  resource === "customers" ? "客户" : resource === "suppliers" ? "供应商" : resource === "labor_costs" ? "人工成本结转" : "合同";
const openImport = (resource: ImportResource) => {
  importResource.value = resource;
  importFile.value = null;
  importPreview.value = null;
  importSubmitAfter.value = false;
  importModalOpen.value = true;
};
const closeImport = () => {
  if (importLoading.value) return;
  importModalOpen.value = false;
  importFile.value = null;
  importPreview.value = null;
  importSubmitAfter.value = false;
};
const selectImportFile = (event: Event) => {
  const input = event.target as HTMLInputElement;
  importFile.value = input.files?.[0] || null;
  importPreview.value = null;
  input.value = "";
  errorMessage.value = "";
};
const IMPORT_TEMPLATE_FILES: Record<ImportResource, string> = {
  customers: "customer",
  suppliers: "supplier",
  contracts: "contract",
  labor_costs: "labor-cost",
};
const downloadImportTemplate = (resource: ImportResource) => {
  const link = document.createElement("a");
  link.href = `/templates/${IMPORT_TEMPLATE_FILES[resource]}-import-template.xlsx`;
  link.download = link.href.split("/").pop() || "导入模板.xlsx";
  document.body.appendChild(link);
  link.click();
  link.remove();
};
const previewImport = async () => {
  if (!importFile.value) {
    errorMessage.value = "请先选择要导入的 Excel 或 CSV 文件";
    return;
  }
  importLoading.value = true;
  errorMessage.value = "";
  try {
    const formData = new FormData();
    formData.append("file", importFile.value);
    importPreview.value = await api<ImportPreview>(`/api/v1/imports/${importResource.value}/preview`, {
      method: "POST",
      body: formData,
    });
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "文件校验失败";
  } finally {
    importLoading.value = false;
  }
};
const executeImport = async () => {
  if (!importFile.value || !importPreview.value || importPreview.value.errors.length) return;
  importLoading.value = true;
  errorMessage.value = "";
  try {
    const formData = new FormData();
    formData.append("file", importFile.value);
    const suffix = importResource.value === "labor_costs" && importSubmitAfter.value ? "?submit=true" : "";
    const result = await api<{ imported: number; submitted?: number }>(`/api/v1/imports/${importResource.value}${suffix}`, {
      method: "POST",
      body: formData,
    });
    const label = importResourceLabel(importResource.value);
    successMessage.value =
      importResource.value === "labor_costs" && result.submitted
        ? `${label}导入成功，共导入 ${result.imported} 条并已提交复核`
        : `${label}导入成功，共导入 ${result.imported} 条`;
    const resource = importResource.value;
    closeImport();
    if (resource === "customers") await refreshCustomers();
    if (resource === "suppliers") await refreshSuppliers();
    if (resource === "contracts") await refreshContracts();
    if (resource === "labor_costs") await refreshProjectExpenses();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "数据导入失败";
  } finally {
    importLoading.value = false;
  }
};
const contractUrl = () => {
  const params = new URLSearchParams();
  if (contractFilterProject.value) params.set("project_id", String(contractFilterProject.value));
  if (contractFilterType.value || contractTab.value)
    params.set("contract_type", contractFilterType.value || contractTab.value);
  if (contractFilterCounterparty.value) params.set("counterparty_id", String(contractFilterCounterparty.value));
  if (contractFilterStatus.value) params.set("status", contractFilterStatus.value);
  if (contractFilterStart.value) params.set("start_date", contractFilterStart.value);
  if (contractFilterEnd.value) params.set("end_date", contractFilterEnd.value);
  if (contractFilterKeyword.value.trim()) params.set("keyword", contractFilterKeyword.value.trim());
  return `/api/v1/contracts?${params.toString()}`;
};
const refreshContracts = async () => {
  if (!canManage("contracts")) return;
  contractsLoading.value = true;
  try {
    projectContracts.value = await api<ProjectContract[]>(contractUrl());
  } finally {
    contractsLoading.value = false;
  }
};
const refreshCashContractOptions = async (contractType: "INCOME" | "EXPENSE") => {
  const loading = contractType === "INCOME" ? incomeContractsLoading : expenseContractsLoading;
  loading.value = true;
  try {
    const options = await api<ProjectContract[]>(
      `/api/v1/contracts?contract_type=${contractType}`,
    );
    if (contractType === "INCOME") incomeContractOptions.value = options;
    else expenseContractOptions.value = options;
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "可用合同加载失败";
  } finally {
    loading.value = false;
  }
};
const findContractCounterparty = async (contract: ProjectContract) => {
  const isCustomer = contract.counterparty_type === "CUSTOMER";
  const currentOptions = isCustomer ? customers.value : suppliers.value;
  let counterparty = currentOptions.find((item) => item.id === contract.counterparty_id);
  if (counterparty) return counterparty;

  // 合同仍可能关联已停用的往来单位，回退查询完整列表，保证历史配置也能带出账户。
  try {
    const resource = isCustomer ? "customers" : "suppliers";
    const options = await api<Customer[]>(`/api/v1/${resource}?active_only=false`);
    if (isCustomer) customers.value = options;
    else suppliers.value = options;
    counterparty = options.find((item) => item.id === contract.counterparty_id);
  } catch {
    return null;
  }
  return counterparty || null;
};
const applyReceiptContractDefaults = async () => {
  const requestId = ++receiptCounterpartyRequest.value;
  const contract = incomeContractOptions.value.find(
    (item) => item.id === Number(receiptForm.contract_id),
  );
  if (!contract) {
    Object.assign(receiptForm, { payer_name: "", payer_bank_name: "", payer_bank_account: "" });
    return;
  }
  const counterparty = await findContractCounterparty(contract);
  if (requestId !== receiptCounterpartyRequest.value) return;
  Object.assign(receiptForm, {
    payer_name: counterparty?.name || contract.counterparty_name || "",
    payer_bank_name: counterparty?.bank_name || "",
    payer_bank_account: counterparty?.bank_account || "",
    tax_rate: contract.tax_rate ?? receiptForm.tax_rate ?? 0,
  });
  syncTaxFields(receiptForm);
};
const applyPaymentContractDefaults = async () => {
  const requestId = ++paymentCounterpartyRequest.value;
  const contract = expenseContractOptions.value.find(
    (item) => item.id === Number(paymentForm.contract_id),
  );
  if (!contract) {
    Object.assign(paymentForm, { payee_name: "", payee_bank_name: "", payee_bank_account: "" });
    return;
  }
  const counterparty = await findContractCounterparty(contract);
  if (requestId !== paymentCounterpartyRequest.value) return;
  Object.assign(paymentForm, {
    payee_name: counterparty?.name || contract.counterparty_name || "",
    payee_bank_name: counterparty?.bank_name || "",
    payee_bank_account: counterparty?.bank_account || "",
    tax_rate: contract.tax_rate ?? paymentForm.tax_rate ?? 0,
  });
  syncTaxFields(paymentForm);
};
const applyReceiptStageDefaults = () => {
  const stage = stageOptionsFor(receiptForm.contract_id).find((item) => item.id === Number(receiptForm.stage_id));
  if (stage?.tax_rate !== undefined) {
    receiptForm.tax_rate = stage.tax_rate || 0;
    syncTaxFields(receiptForm);
  }
};
const applyPaymentStageDefaults = () => {
  const stage = stageOptionsFor(paymentForm.contract_id).find((item) => item.id === Number(paymentForm.stage_id));
  if (stage?.tax_rate !== undefined) {
    paymentForm.tax_rate = stage.tax_rate || 0;
    syncTaxFields(paymentForm);
  }
};
const loadProjectBudgetItems = async (projectId: number) => {
  if (!projectId) {
    projectBudgetItems.value = [];
    return [];
  }
  projectBudgetLoading.value = true;
  try {
    const rows = await api<ProjectBudgetItem[]>(`/api/v1/projects/${projectId}/budget-items`);
    projectBudgetItems.value = rows;
    return rows;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "项目预算项加载失败";
    return [];
  } finally {
    projectBudgetLoading.value = false;
  }
};
const budgetOptionsForContract = computed(() =>
  projectBudgetItems.value.filter((item) => item.is_active && ["CONTRACT_PAYMENT", "MIXED"].includes(item.source_kind)),
);
const budgetOptionsForExpense = computed(() =>
  projectBudgetItems.value.filter((item) => item.is_active && ["PROJECT_EXPENSE", "MIXED"].includes(item.source_kind)),
);
const selectedContractBudgetItem = computed(() =>
  projectBudgetItems.value.find((item) => item.id === Number(contractForm.budget_item_id)) || null,
);
const selectedExpenseBudgetItem = computed(() =>
  projectBudgetItems.value.find((item) => item.id === Number(expenseForm.budget_item_id)) || null,
);
const resetContractForm = () => {
  editingContractId.value = null;
  editingContractProjectName.value = "";
  contractFormOpen.value = false;
  contractAttachments.value = [];
  pendingContractFiles.value = [];
  Object.assign(contractForm, {
    contract_no: "",
    name: "",
    project_id: 0,
    contract_type: "INCOME",
    counterparty_type: "CUSTOMER",
    counterparty_id: 0,
    amount: 0,
    amount_without_tax: 0,
    tax_rate: 0,
    tax_amount: 0,
    budget_item_id: null,
    sign_date: "",
    start_date: "",
    end_date: "",
    status: "ACTIVE",
    description: "",
  });
};
const refreshContractProjectOptions = async () => {
  contractProjectsLoading.value = true;
  contractProjectsError.value = "";
  try {
    projects.value = await api<Project[]>("/api/v1/projects");
  } catch (error) {
    contractProjectsError.value = error instanceof Error ? error.message : "项目选项加载失败";
  } finally {
    contractProjectsLoading.value = false;
  }
};
const openContractForm = () => {
  resetContractForm();
  contractFormOpen.value = true;
  void refreshContractProjectOptions();
};
const editContract = (item: ProjectContract) => {
  editingContractId.value = item.id;
  editingContractProjectName.value = item.project_name;
  contractFormOpen.value = true;
  void refreshContractProjectOptions();
  contractAttachments.value = [];
  pendingContractFiles.value = [];
  Object.assign(contractForm, {
    contract_no: item.contract_no,
    name: item.name,
    project_id: item.project_id,
    contract_type: item.contract_type,
    counterparty_type: item.counterparty_type,
    counterparty_id: item.counterparty_id,
    amount: item.amount,
    amount_without_tax: item.amount_without_tax ?? item.amount,
    tax_rate: item.tax_rate ?? 0,
    tax_amount: item.tax_amount ?? 0,
    budget_item_id: item.budget_item_id || null,
    sign_date: item.sign_date || "",
    start_date: item.start_date || "",
    end_date: item.end_date || "",
    status: item.status,
    description: item.description || "",
  });
  void loadContractAttachments(item.id);
};
const saveContract = async (statusOverride?: string) => {
  syncTaxFields(contractForm, "net");
  if (!contractForm.project_id || !contractForm.counterparty_id) {
    errorMessage.value = "请选择项目和往来单位";
    return;
  }
  if (contractForm.contract_type === "EXPENSE" && !contractForm.budget_item_id) {
    errorMessage.value = "支出合同请选择预算项，系统会自动带出成本大小类";
    return;
  }
  try {
    const editingId = editingContractId.value;
    const wasEditing = Boolean(editingId);
    const pendingFiles = [...pendingContractFiles.value];
    const url = editingId
      ? `/api/v1/contracts/${editingId}`
      : "/api/v1/contracts";
    const payload = {
      ...contractForm,
      budget_item_id: contractForm.contract_type === "EXPENSE" ? contractForm.budget_item_id : null,
      status: statusOverride || contractForm.status,
      sign_date: contractForm.sign_date || null,
      start_date: contractForm.start_date || null,
      end_date: contractForm.end_date || null,
    };
    const savedContract = await api<ProjectContract>(url, {
      method: editingId ? "PATCH" : "POST",
      body: JSON.stringify(payload),
    });
    editingContractId.value = savedContract.id;
    contractFormOpen.value = true;
    Object.assign(contractForm, {
      contract_no: savedContract.contract_no,
      name: savedContract.name,
      project_id: savedContract.project_id,
      contract_type: savedContract.contract_type,
      counterparty_type: savedContract.counterparty_type,
      counterparty_id: savedContract.counterparty_id,
      amount: savedContract.amount,
      budget_item_id: savedContract.budget_item_id || null,
      sign_date: savedContract.sign_date || "",
      start_date: savedContract.start_date || "",
      end_date: savedContract.end_date || "",
      status: savedContract.status,
      description: savedContract.description || "",
    });
    const failedFiles = pendingFiles.length
      ? await uploadContractFiles(savedContract.id, pendingFiles)
      : [];
    pendingContractFiles.value = failedFiles;
    await Promise.all([refreshContracts(), loadContractAttachments(savedContract.id)]);
    if (selectedContract.value?.id === savedContract.id) {
      selectedContract.value = await api<ProjectContract>(`/api/v1/contracts/${savedContract.id}`);
      if (page.value !== "contractDetail") contractFormOpen.value = false;
    }
    successMessage.value = statusOverride === "DRAFT"
      ? "合同草稿已保存"
      : wasEditing
        ? "合同已更新"
        : "合同已创建";
    if (pendingFiles.length && failedFiles.length) {
      errorMessage.value = `合同已保存，但以下附件上传失败：${pendingFileNames(failedFiles)}`;
    } else if (pendingFiles.length) {
      successMessage.value += `，已自动上传 ${pendingFiles.length} 个附件`;
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同保存失败";
  }
};
const saveContractDraft = () => saveContract("DRAFT");
const loadContractAttachments = async (contractId: number) => {
  contractAttachmentsLoading.value = true;
  try {
    contractAttachments.value = await api<ContractAttachment[]>(
      `/api/v1/contracts/${contractId}/attachments`,
    );
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同附件加载失败";
  } finally {
    contractAttachmentsLoading.value = false;
  }
};
const attachmentSizeText = (size: number) => {
  if (size < 1024) return `${size} B`;
  if (size < 1024 * 1024) return `${(size / 1024).toFixed(1)} KB`;
  return `${(size / (1024 * 1024)).toFixed(1)} MB`;
};
const attachmentKindLabel = (kind: DocumentAttachment["preview_kind"]) =>
  ({ word: "文档", excel: "表格", powerpoint: "演示文稿", pdf: "PDF 文件", image: "图片", download: "文件" })[kind];
const attachmentApiName = (attachment: DocumentAttachment) =>
  attachment.document_type
    ? "cash-attachments"
    : "entry_id" in attachment
      ? "project-cost-attachments"
      : "expense_id" in attachment
        ? "project-expense-attachments"
        : "contract-attachments";
const attachmentAuthHeaders = () => {
  return authHeaders();
};
const uploadAttachmentFile = async (url: string, file: File) => {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(url, {
    method: "POST",
    headers: attachmentAuthHeaders(),
    credentials: "include",
    body: formData,
  });
  if (!response.ok) {
    clearAuthOnUnauthorized(response.status);
    const body = await response.json().catch(() => ({}));
    if (response.status === 413) throw new Error("附件不能超过 50MB");
    if (response.status === 401) throw new Error("登录已失效，请重新打开飞书页面");
    const detail = typeof body.detail === "string" ? body.detail : `上传失败（${response.status}）`;
    throw new Error(detail);
  }
};
const pendingFileNames = (files: File[]) => files.map((file) => file.name).join("、");
const removePendingFile = (target: "CONTRACT" | "RECEIPT" | "PAYMENT", index: number) => {
  const files = target === "CONTRACT"
    ? pendingContractFiles.value
    : target === "RECEIPT" ? pendingReceiptFiles.value : pendingPaymentFiles.value;
  files.splice(index, 1);
};
const uploadContractFiles = async (contractId: number, files: File[]) => {
  const failed: File[] = [];
  contractAttachmentUploading.value = true;
  try {
    for (const file of files) {
      try {
        await uploadAttachmentFile(`/api/v1/contracts/${contractId}/attachments`, file);
      } catch {
        failed.push(file);
      }
    }
  } finally {
    contractAttachmentUploading.value = false;
  }
  return failed;
};
const uploadContractAttachment = async (event: Event) => {
  const input = event.target as HTMLInputElement;
  const files = Array.from(input.files || []);
  input.value = "";
  if (!files.length) return;
  if (!editingContractId.value) {
    pendingContractFiles.value.push(...files);
    successMessage.value = `已选择 ${files.length} 个合同附件，保存后自动上传`;
    return;
  }
  const failed = await uploadContractFiles(editingContractId.value, files);
  await loadContractAttachments(editingContractId.value);
  if (failed.length) {
    errorMessage.value = `合同附件上传失败：${pendingFileNames(failed)}`;
  } else {
    successMessage.value = `合同附件已上传（${files.length} 个）`;
  }
};
const loadCashAttachments = async (documentType: "RECEIPT" | "PAYMENT", documentId: number) => {
  const target = documentType === "RECEIPT" ? receiptAttachments : paymentAttachments;
  const busy = documentType === "RECEIPT" ? receiptAttachmentsLoading : paymentAttachmentsLoading;
  busy.value = true;
  try {
    target.value = await api<DocumentAttachment[]>(
      `/api/v1/${documentType === "RECEIPT" ? "receipts" : "payments"}/${documentId}/attachments`,
    );
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "单据附件加载失败";
  } finally {
    busy.value = false;
  }
};
const uploadCashFiles = async (documentType: "RECEIPT" | "PAYMENT", documentId: number, files: File[]) => {
  const failed: File[] = [];
  cashAttachmentUploading.value = documentType;
  try {
    const resource = documentType === "RECEIPT" ? "receipts" : "payments";
    for (const file of files) {
      try {
        await uploadAttachmentFile(`/api/v1/${resource}/${documentId}/attachments`, file);
      } catch {
        failed.push(file);
      }
    }
  } finally {
    cashAttachmentUploading.value = "";
  }
  return failed;
};
const uploadCashAttachment = async (event: Event, documentType: "RECEIPT" | "PAYMENT") => {
  const input = event.target as HTMLInputElement;
  const files = Array.from(input.files || []);
  input.value = "";
  if (!files.length) return;
  const documentId = documentType === "RECEIPT" ? editingReceiptId.value : editingPaymentId.value;
  if (!documentId) {
    const target = documentType === "RECEIPT" ? pendingReceiptFiles : pendingPaymentFiles;
    target.value.push(...files);
    successMessage.value = `已选择 ${files.length} 个${documentType === "RECEIPT" ? "合同收款单" : "合同付款单"}附件，保存后自动上传`;
    return;
  }
  const failed = await uploadCashFiles(documentType, documentId, files);
  await loadCashAttachments(documentType, documentId);
  if (failed.length) {
    errorMessage.value = `${documentType === "RECEIPT" ? "合同收款单" : "合同付款单"}附件上传失败：${pendingFileNames(failed)}`;
  } else {
    successMessage.value = `${documentType === "RECEIPT" ? "合同收款单" : "合同付款单"}附件已上传（${files.length} 个）`;
  }
};
const closeAttachmentPreview = () => {
  if (attachmentPreviewUrl.value) URL.revokeObjectURL(attachmentPreviewUrl.value);
  attachmentPreviewOpen.value = false;
  attachmentPreviewLoading.value = false;
  attachmentPreviewUrl.value = "";
  attachmentPreviewError.value = "";
  attachmentPreviewItem.value = null;
};
const previewContractAttachment = async (attachment: DocumentAttachment) => {
  if (!attachment.can_preview) return;
  closeAttachmentPreview();
  attachmentPreviewItem.value = attachment;
  attachmentPreviewOpen.value = true;
  attachmentPreviewLoading.value = true;
  try {
    const response = await fetch(`/api/v1/${attachmentApiName(attachment)}/${attachment.id}/preview`, {
      headers: attachmentAuthHeaders(),
      credentials: "include",
    });
    if (!response.ok) {
      clearAuthOnUnauthorized(response.status);
      const body = await response.json().catch(() => ({}));
      throw new Error(typeof body.detail === "string" ? body.detail : `预览失败（${response.status}）`);
    }
    attachmentPreviewUrl.value = URL.createObjectURL(await response.blob());
  } catch (error) {
    attachmentPreviewError.value = error instanceof Error ? error.message : "合同附件预览失败";
  } finally {
    attachmentPreviewLoading.value = false;
  }
};
const downloadContractAttachment = async (attachment: DocumentAttachment) => {
  try {
    const response = await fetch(`/api/v1/${attachmentApiName(attachment)}/${attachment.id}/download`, {
      headers: attachmentAuthHeaders(),
      credentials: "include",
    });
    if (!response.ok) {
      clearAuthOnUnauthorized(response.status);
      const body = await response.json().catch(() => ({}));
      throw new Error(typeof body.detail === "string" ? body.detail : `下载失败（${response.status}）`);
    }
    const url = URL.createObjectURL(await response.blob());
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = attachment.file_name;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同附件下载失败";
  }
};
const deleteContractAttachment = async (attachment: DocumentAttachment) => {
  if (!window.confirm(`确定删除附件“${attachment.file_name}”吗？`)) return;
  try {
    await api(`/api/v1/${attachmentApiName(attachment)}/${attachment.id}`, { method: "DELETE" });
    if (attachment.document_type === "RECEIPT" && attachment.document_id) {
      await loadCashAttachments("RECEIPT", attachment.document_id);
    } else if (attachment.document_type === "PAYMENT" && attachment.document_id) {
      await loadCashAttachments("PAYMENT", attachment.document_id);
    } else {
      const reloadContractId = editingContractId.value || selectedContract.value?.id;
      if (reloadContractId) await loadContractAttachments(reloadContractId);
    }
    successMessage.value = `${attachment.document_type === "RECEIPT" ? "合同收款单" : attachment.document_type === "PAYMENT" ? "合同付款单" : "合同"}附件已删除`;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同附件删除失败";
  }
};
const deleteContract = async (item: ProjectContract) => {
  if (!window.confirm(`确定终止合同“${item.name}”吗？`)) return;
  try {
    await api(`/api/v1/contracts/${item.id}`, { method: "DELETE" });
    await refreshContracts();
    successMessage.value = "合同已终止";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同删除失败";
  }
};
const activateContract = async (item: ProjectContract) => {
  if (!window.confirm(`确定激活合同“${item.name}”吗？阶段含税金额合计必须等于合同含税金额。`)) return;
  try {
    await api<ProjectContract>(`/api/v1/contracts/${item.id}/activate`, {
      method: "POST",
    });
    await refreshContracts();
    successMessage.value = "合同已激活";
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "合同激活失败";
  }
};
const contractStagesOf = (contractId: number) => projectContractStages.value.filter((item) => item.contract_id === contractId);
const loadContractStages = async (contractId: number) => {
  stageContractId.value = contractId;
  projectContractStages.value = [];
  contractStagesLoading.value = true;
  try {
    projectContractStages.value = await api<ProjectContractStage[]>(
      `/api/v1/contracts/${contractId}/stages`,
    );
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同阶段加载失败";
  } finally {
    contractStagesLoading.value = false;
  }
};
const loadContractDetailStages = async (contractId: number) => {
  contractDetailStages.value = await api<ProjectContractStage[]>(
    `/api/v1/contracts/${contractId}/stages`,
  );
};
const openContractDetail = async (item: ProjectContract) => {
  if (!canManage("contracts")) {
    errorMessage.value = "你没有合同管理权限";
    return;
  }
  selectedContract.value = item;
  if (page.value !== "contractDetail") contractDetailReturnPage.value = page.value === "expenseContractAnalysis" ? "expenseContractAnalysis" : "projectContracts";
  contractDetailStages.value = [];
  contractAttachments.value = [];
  contractDetailError.value = "";
  contractDetailLoading.value = true;
  page.value = "contractDetail";
  window.scrollTo(0, 0);
  try {
    const [contract, stages] = await Promise.all([
      api<ProjectContract>(`/api/v1/contracts/${item.id}`),
      api<ProjectContractStage[]>(`/api/v1/contracts/${item.id}/stages`),
      loadContractAttachments(item.id),
    ]);
    selectedContract.value = contract;
    contractDetailStages.value = stages;
  } catch (error) {
    contractDetailError.value =
      error instanceof Error ? error.message : "合同详情加载失败";
  } finally {
    contractDetailLoading.value = false;
  }
};
const closeContractDetail = () => {
  selectedContract.value = null;
  contractDetailStages.value = [];
  contractAttachments.value = [];
  contractDetailError.value = "";
  go(contractDetailReturnPage.value);
};
const openContractStages = (item: ProjectContract) => {
  stageContractId.value = item.id;
  stageListOpen.value = true;
  stageFormOpen.value = false;
  void loadContractStages(item.id);
};
const openStageForm = (contractId: number, stage: ProjectContractStage | null = null) => {
  stageContractId.value = contractId;
  editingStageId.value = stage?.id ?? null;
  stageFormOpen.value = true;
  Object.assign(stageForm, {
    name: stage?.name || "",
    amount: stage?.amount || 0,
    amount_without_tax: stage?.amount_without_tax ?? stage?.amount ?? 0,
    tax_rate: stage?.tax_rate ?? 0,
    tax_amount: stage?.tax_amount ?? 0,
    planned_date: stage?.planned_date || "",
    payment_applied_at: stage?.payment_applied_at?.slice(0, 16) || "",
    remind_days_before: stage?.remind_days_before ?? 7,
    reminder_paused: stage?.reminder_paused ?? false,
    sort_order: stage?.sort_order || 0,
    status: stage?.status || "PENDING",
  });
  if (!stage) void loadContractStages(contractId);
};
const saveStage = async () => {
  syncTaxFields(stageForm, "net");
  const contractId = stageContractId.value;
  if (!stageForm.name) {
    errorMessage.value = "请填写阶段名称";
    return;
  }
  try {
    const url = editingStageId.value
      ? `/api/v1/contract-stages/${editingStageId.value}`
      : `/api/v1/contracts/${contractId}/stages`;
    const payload = {
      ...stageForm,
      planned_date: stageForm.planned_date || null,
      payment_applied_at: stageForm.payment_applied_at || null,
    };
    await api<ProjectContractStage>(url, {
      method: editingStageId.value ? "PATCH" : "POST",
      body: JSON.stringify(payload),
    });
    const wasEditing = Boolean(editingStageId.value);
    stageFormOpen.value = false;
    const reloads: Promise<unknown>[] = [refreshContracts()];
    if (stageListOpen.value) reloads.push(loadContractStages(contractId));
    if (selectedContract.value?.id === contractId) {
      reloads.push(loadContractDetailStages(contractId));
      const updatedContract = api<ProjectContract>(`/api/v1/contracts/${contractId}`);
      reloads.push(updatedContract.then((contract) => { selectedContract.value = contract; }));
    }
    await Promise.all(reloads);
    successMessage.value = wasEditing ? "阶段已更新" : "阶段已创建";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "阶段保存失败";
  }
};
const deleteStage = async (stage: ProjectContractStage) => {
  if (!window.confirm(`确定删除阶段“${stage.name}”吗？`)) return;
  try {
    await api(`/api/v1/contract-stages/${stage.id}`, { method: "DELETE" });
    const reloads: Promise<unknown>[] = [refreshContracts()];
    if (stageListOpen.value) reloads.push(loadContractStages(stage.contract_id));
    if (selectedContract.value?.id === stage.contract_id) {
      reloads.push(loadContractDetailStages(stage.contract_id));
    }
    await Promise.all(reloads);
    successMessage.value = "阶段已删除";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "阶段删除失败";
  }
};
const receiptUrl = () => {
  const params = new URLSearchParams();
  if (receiptFilterProject.value) params.set("project_id", String(receiptFilterProject.value));
  if (receiptFilterContract.value) params.set("contract_id", String(receiptFilterContract.value));
  if (receiptFilterStatus.value) params.set("status", receiptFilterStatus.value);
  if (receiptFilterStart.value) params.set("period_start", receiptFilterStart.value);
  if (receiptFilterEnd.value) params.set("period_end", receiptFilterEnd.value);
  if (receiptFilterKeyword.value.trim()) params.set("keyword", receiptFilterKeyword.value.trim());
  return `/api/v1/receipts?${params.toString()}`;
};
const refreshReceipts = async () => {
  if (!canManage("receipts")) return;
  receiptsLoading.value = true;
  void refreshCashContractOptions("INCOME");
  try {
    receipts.value = await api<Receipt[]>(receiptUrl());
  } finally {
    receiptsLoading.value = false;
  }
};
const openReceiptApproval = async (item: Receipt) => {
  try {
    selectedReceipt.value = await api<Receipt>(`/api/v1/receipts/${item.id}`);
    await loadCashAttachments("RECEIPT", item.id);
    go("receiptDetail");
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "合同收款单详情加载失败";
  }
};
const resetReceiptForm = () => {
  editingReceiptId.value = null;
  receiptFormOpen.value = false;
  receiptAttachments.value = [];
  receiptAttachmentsLoading.value = false;
  pendingReceiptFiles.value = [];
  Object.assign(receiptForm, {
    contract_id: 0,
    stage_id: null,
    amount: 0,
    amount_without_tax: 0,
    tax_rate: 0,
    tax_amount: 0,
    receipt_date: applicationDate(),
    payer_name: "",
    payer_bank_name: "",
    payer_bank_account: "",
    comment: "",
  });
};
const openReceiptForm = async (item: Receipt | null = null) => {
  editingReceiptId.value = item?.id ?? null;
  receiptFormOpen.value = true;
  receiptAttachments.value = [];
  pendingReceiptFiles.value = [];
  Object.assign(receiptForm, {
    contract_id: item?.contract_id || 0,
    stage_id: item?.stage_id || null,
    amount: item?.amount || 0,
    amount_without_tax: item?.amount_without_tax ?? item?.amount ?? 0,
    tax_rate: item?.tax_rate ?? 0,
    tax_amount: item?.tax_amount ?? 0,
    receipt_date: item?.receipt_date || applicationDate(),
    payer_name: item?.payer_name || "",
    payer_bank_name: item?.payer_bank_name || "",
    payer_bank_account: item?.payer_bank_account || "",
    comment: item?.comment || "",
  });
  await refreshCashContractOptions("INCOME");
  if (receiptForm.contract_id) await loadContractStages(receiptForm.contract_id);
  if (editingReceiptId.value) await loadCashAttachments("RECEIPT", editingReceiptId.value);
};
const saveReceipt = async () => {
  syncTaxFields(receiptForm, "net");
  if (
    !receiptForm.contract_id ||
    !receiptForm.stage_id ||
    !receiptForm.payer_name ||
    !receiptForm.payer_bank_name ||
    !receiptForm.payer_bank_account ||
    !receiptForm.amount
  ) {
    errorMessage.value = "请填写收入合同、收款阶段、付款方姓名、付款银行、付款账号和含税金额";
    return;
  }
  if (Number(receiptForm.amount) > receiptStageRemaining.value) {
    errorMessage.value = `本次金额不能超过阶段剩余应收 ${moneyText(receiptStageRemaining.value)}`;
    return;
  }
  try {
    const wasEditing = Boolean(editingReceiptId.value);
    const pendingFiles = [...pendingReceiptFiles.value];
    const url = editingReceiptId.value
      ? `/api/v1/receipts/${editingReceiptId.value}`
      : "/api/v1/receipts";
    let savedReceipt = await api<Receipt>(url, {
      method: editingReceiptId.value ? "PATCH" : "POST",
      body: JSON.stringify(receiptForm),
    });
    editingReceiptId.value = savedReceipt.id;
    receiptFormOpen.value = true;
    Object.assign(receiptForm, {
      contract_id: savedReceipt.contract_id,
      stage_id: savedReceipt.stage_id,
      amount: savedReceipt.amount,
      receipt_date: savedReceipt.receipt_date,
      payer_name: savedReceipt.payer_name,
      payer_bank_name: savedReceipt.payer_bank_name || "",
      payer_bank_account: savedReceipt.payer_bank_account || "",
      comment: savedReceipt.comment || "",
    });
    const failedFiles = pendingFiles.length
      ? await uploadCashFiles("RECEIPT", savedReceipt.id, pendingFiles)
      : [];
    pendingReceiptFiles.value = failedFiles;
    if (wasEditing && !failedFiles.length) {
      try {
        savedReceipt = await api<Receipt>(`/api/v1/receipts/${savedReceipt.id}/submit`, {
          method: "POST",
        });
      } catch (error) {
        await refreshReceipts();
        await loadCashAttachments("RECEIPT", savedReceipt.id);
        errorMessage.value = `合同收款单已保存为草稿，但提交审批失败：${error instanceof Error ? error.message : "审批流程配置异常"}`;
        return;
      }
    }
    await refreshReceipts();
    await loadCashAttachments("RECEIPT", savedReceipt.id);
    successMessage.value = wasEditing ? "合同收款单已更新并重新提交" : "合同收款单已提交";
    if (failedFiles.length) {
      successMessage.value = "合同收款单已保存为草稿";
      errorMessage.value = `以下附件上传失败，修复后再提交：${pendingFileNames(failedFiles)}`;
    } else if (pendingFiles.length) {
      successMessage.value += `，已自动上传 ${pendingFiles.length} 个附件`;
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同收款单保存失败";
  }
};
const approveReceipt = async (item: Receipt) => {
  if (!window.confirm(`确认通过合同收款单 ${item.receipt_no}，并计入项目已收吗？`)) return;
  try {
    const updated = await api<Receipt>(`/api/v1/receipts/${item.id}/approve`, { method: "POST" });
    if (selectedReceipt.value?.id === updated.id) selectedReceipt.value = updated;
    await refreshReceipts();
    successMessage.value = "合同收款单已确认入账";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同收款单审批失败";
  }
};
const rejectReceipt = async (item: Receipt) => {
  const reason = window.prompt("请输入驳回原因", "");
  if (!reason) return;
  try {
    const updated = await api<Receipt>(`/api/v1/receipts/${item.id}/reject`, {
      method: "POST",
      body: JSON.stringify({ reason }),
    });
    if (selectedReceipt.value?.id === updated.id) selectedReceipt.value = updated;
    await refreshReceipts();
    successMessage.value = "合同收款单已驳回";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "收款驳回失败";
  }
};
const withdrawReceipt = async (item: Receipt) => {
  if (!window.confirm(`确定撤回合同收款单 ${item.receipt_no}，并恢复为草稿吗？`)) return;
  try {
    const updated = await api<Receipt>(`/api/v1/receipts/${item.id}/withdraw`, { method: "POST" });
    if (selectedReceipt.value?.id === updated.id) selectedReceipt.value = updated;
    await refreshReceipts();
    successMessage.value = "合同收款单已撤回，可重新编辑提交";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同收款单撤回失败";
  }
};
const reverseReceipt = async (item: Receipt) => {
  if (!window.confirm(`确定冲销合同收款单 ${item.receipt_no} 吗？`)) return;
  try {
    await api<Receipt>(`/api/v1/receipts/${item.id}/reverse`, { method: "POST" });
    await refreshReceipts();
    successMessage.value = "合同收款单已冲销";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "收款冲销失败";
  }
};
const deleteReceipt = async (item: Receipt) => {
  if (!window.confirm(`确定删除合同收款单 ${item.receipt_no} 吗？`)) return;
  try {
    await api(`/api/v1/receipts/${item.id}`, { method: "DELETE" });
    await refreshReceipts();
    successMessage.value = "合同收款单已删除";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同收款单删除失败";
  }
};
const paymentUrl = () => {
  const params = new URLSearchParams();
  if (paymentFilterProject.value) params.set("project_id", String(paymentFilterProject.value));
  if (paymentFilterContract.value) params.set("contract_id", String(paymentFilterContract.value));
  if (paymentFilterStatus.value) params.set("status", paymentFilterStatus.value);
  if (paymentFilterStart.value) params.set("period_start", paymentFilterStart.value);
  if (paymentFilterEnd.value) params.set("period_end", paymentFilterEnd.value);
  if (paymentFilterKeyword.value.trim()) params.set("keyword", paymentFilterKeyword.value.trim());
  return `/api/v1/payments?${params.toString()}`;
};
const refreshPayments = async () => {
  if (!canManage("payments")) return;
  paymentsLoading.value = true;
  void refreshCashContractOptions("EXPENSE");
  try {
    payments.value = await api<Payment[]>(paymentUrl());
  } finally {
    paymentsLoading.value = false;
  }
};
const receiptLedgerUrl = () => {
  const params = new URLSearchParams({ period_month: receiptLedgerMonth.value });
  if (receiptLedgerProject.value) params.set("project_id", String(receiptLedgerProject.value));
  if (receiptLedgerCustomer.value) params.set("customer_id", String(receiptLedgerCustomer.value));
  if (receiptLedgerStatus.value) params.set("status", receiptLedgerStatus.value);
  if (receiptLedgerKeyword.value.trim()) params.set("keyword", receiptLedgerKeyword.value.trim());
  return `/api/v1/receipt-ledger?${params.toString()}`;
};
const refreshReceiptLedger = async () => {
  if (!canManage("receipt_ledger")) return;
  receiptLedgerLoading.value = true;
  try {
    const result = await api<ReceiptLedgerList>(receiptLedgerUrl());
    receiptLedgerRows.value = result.items;
    receiptLedgerSummary.value = result.summary;
  } finally {
    receiptLedgerLoading.value = false;
  }
};
const openReceiptPlanForm = (row: ReceiptLedgerRow) => {
  editingReceiptPlan.value = row;
  Object.assign(receiptPlanForm, {
    period_month: receiptLedgerMonth.value,
    contract_id: row.contract_id,
    plan_amount: row.current_plan_amount || 0,
    progress_note: row.progress_note || "",
    expected_finish_date: row.expected_finish_date || "",
    remark: row.remark || "",
  });
  receiptPlanFormOpen.value = true;
};
const saveReceiptPlan = async () => {
  if (!receiptPlanForm.contract_id) {
    errorMessage.value = "请选择收入合同";
    return;
  }
  try {
    await api<ReceiptLedgerRow>("/api/v1/receipt-ledger/plans", {
      method: "POST",
      body: JSON.stringify({
        ...receiptPlanForm,
        expected_finish_date: receiptPlanForm.expected_finish_date || null,
      }),
    });
    receiptPlanFormOpen.value = false;
    await refreshReceiptLedger();
    successMessage.value = "回款计划已保存";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "回款计划保存失败";
  }
};
const paymentPlanUrl = () => {
  const params = new URLSearchParams({ period_month: paymentPlanMonth.value });
  if (paymentPlanProject.value) params.set("project_id", String(paymentPlanProject.value));
  if (paymentPlanSource.value) params.set("source_type", paymentPlanSource.value);
  if (paymentPlanPayeeType.value) params.set("payee_type", paymentPlanPayeeType.value);
  if (paymentPlanStatus.value) params.set("status", paymentPlanStatus.value);
  if (paymentPlanKeyword.value.trim()) params.set("keyword", paymentPlanKeyword.value.trim());
  return `/api/v1/payment-plans?${params.toString()}`;
};
const refreshPaymentPlans = async () => {
  if (!canManage("payment_plan")) return;
  paymentPlansLoading.value = true;
  void refreshCashContractOptions("EXPENSE");
  try {
    const result = await api<PaymentPlanList>(paymentPlanUrl());
    paymentPlans.value = result.items;
    paymentPlanSummary.value = result.summary;
  } finally {
    paymentPlansLoading.value = false;
  }
};
const resetPaymentPlanForm = () => {
  editingPaymentPlanId.value = null;
  paymentPlanFormOpen.value = false;
  Object.assign(paymentPlanForm, {
    period_month: paymentPlanMonth.value,
    department_id: user.value.department_id || null,
    handler_user_id: activeUserId.value || null,
    payment_category: "采购货款",
    source_type: "CONTRACT_STAGE",
    project_id: null,
    contract_id: null,
    contract_stage_id: null,
    payee_type: "SUPPLIER",
    payee_ref_id: null,
    payee_name_snapshot: "",
    payee_bank_snapshot: "",
    payee_account: "",
    planned_amount: 0,
    payment_method: "银行转账",
    planned_pay_date: applicationDate(),
    purpose: "",
    has_finance_material: true,
    is_urgent: false,
    status: "SUBMITTED",
    remark: "",
  });
};
const openPaymentPlanForm = async (item: PaymentPlan | null = null) => {
  resetPaymentPlanForm();
  selectedPaymentPlan.value = null;
  editingPaymentPlanId.value = item?.id ?? null;
  Object.assign(paymentPlanForm, {
    period_month: item?.period_month || paymentPlanMonth.value,
    department_id: item?.department_id || user.value.department_id || null,
    handler_user_id: item?.handler_user_id || activeUserId.value || null,
    payment_category: item?.payment_category || "采购货款",
    source_type: item?.source_type || "CONTRACT_STAGE",
    project_id: item?.project_id || null,
    contract_id: item?.contract_id || null,
    contract_stage_id: item?.contract_stage_id || null,
    payee_type: item?.payee_type || "SUPPLIER",
    payee_ref_id: item?.payee_ref_id || null,
    payee_name_snapshot: item?.payee_name_snapshot || "",
    payee_bank_snapshot: item?.payee_bank_snapshot || "",
    payee_account: "",
    planned_amount: item?.planned_amount || 0,
    payment_method: item?.payment_method || "银行转账",
    planned_pay_date: item?.planned_pay_date || applicationDate(),
    purpose: item?.purpose || "",
    has_finance_material: item?.has_finance_material ?? true,
    is_urgent: item?.is_urgent || false,
    status: (item?.status === "CANCELLED" ? "CANCELLED" : item?.status || "SUBMITTED") as "DRAFT" | "SUBMITTED" | "CANCELLED",
    remark: item?.remark || "",
  });
  if (paymentPlanForm.contract_id) await loadContractStages(paymentPlanForm.contract_id);
  paymentPlanFormOpen.value = true;
};
const openPaymentPlanDetail = (item: PaymentPlan) => {
  selectedPaymentPlan.value = item;
  paymentPlanFormOpen.value = false;
};
const applyPaymentPlanContract = async () => {
  const requestId = ++paymentPlanCounterpartyRequest.value;
  const contract = expenseContractOptions.value.find((item) => item.id === Number(paymentPlanForm.contract_id));
  paymentPlanForm.contract_stage_id = null;
  if (!contract) {
    Object.assign(paymentPlanForm, {
      project_id: null,
      payee_ref_id: null,
      payee_name_snapshot: "",
      payee_bank_snapshot: "",
      payee_account: "",
    });
    return;
  }
  paymentPlanForm.project_id = contract.project_id;
  paymentPlanForm.payee_type = contract.counterparty_type === "SUPPLIER" ? "SUPPLIER" : "COMPANY";
  paymentPlanForm.payee_ref_id = contract.counterparty_id || null;
  const [counterparty] = await Promise.all([
    findContractCounterparty(contract),
    loadContractStages(contract.id),
  ]);
  if (requestId !== paymentPlanCounterpartyRequest.value) return;
  Object.assign(paymentPlanForm, {
    payee_name_snapshot: counterparty?.name || contract.counterparty_name || "",
    payee_bank_snapshot: counterparty?.bank_branch || counterparty?.bank_name || "",
    payee_account: counterparty?.bank_account || "",
  });
};
const applyPaymentPlanSupplier = () => {
  const supplier = suppliers.value.find((item) => item.id === paymentPlanForm.payee_ref_id);
  if (!supplier) return;
  paymentPlanForm.payee_name_snapshot = supplier.name;
  paymentPlanForm.payee_bank_snapshot = supplier.bank_branch || supplier.bank_name || "";
  paymentPlanForm.payee_account = supplier.bank_account || "";
};
const paymentPlanPayload = () => ({
  ...paymentPlanForm,
  department_id: paymentPlanForm.department_id || null,
  handler_user_id: paymentPlanForm.handler_user_id || null,
  project_id: paymentPlanForm.source_type === "MANUAL" ? paymentPlanForm.project_id || null : paymentPlanForm.project_id,
  contract_id: paymentPlanForm.source_type === "CONTRACT_STAGE" ? paymentPlanForm.contract_id : null,
  contract_stage_id: paymentPlanForm.source_type === "CONTRACT_STAGE" ? paymentPlanForm.contract_stage_id : null,
  payee_ref_id: paymentPlanForm.payee_ref_id || null,
  planned_pay_date: paymentPlanForm.planned_pay_date || null,
});
const savePaymentPlan = async () => {
  if (paymentPlanForm.source_type === "CONTRACT_STAGE" && (!paymentPlanForm.contract_id || !paymentPlanForm.contract_stage_id)) {
    errorMessage.value = "来源为支出合同阶段时，必须选择支出合同和合同阶段";
    return;
  }
  if (paymentPlanForm.source_type === "PROJECT_EXPENSE" && !paymentPlanForm.project_id) {
    errorMessage.value = "来源为项目费用时，必须选择项目";
    return;
  }
  if (!paymentPlanForm.payee_name_snapshot || !paymentPlanForm.planned_amount || !paymentPlanForm.purpose) {
    errorMessage.value = "请填写收款方、计划付款金额和资金用途";
    return;
  }
  try {
    const url = editingPaymentPlanId.value ? `/api/v1/payment-plans/${editingPaymentPlanId.value}` : "/api/v1/payment-plans";
    await api<PaymentPlan>(url, {
      method: editingPaymentPlanId.value ? "PATCH" : "POST",
      body: JSON.stringify(paymentPlanPayload()),
    });
    paymentPlanFormOpen.value = false;
    await refreshPaymentPlans();
    successMessage.value = "付款计划已保存";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "付款计划保存失败";
  }
};
const cancelPaymentPlan = async (item: PaymentPlan) => {
  if (!window.confirm(`确定取消付款计划 ${item.plan_no} 吗？`)) return;
  try {
    await api(`/api/v1/payment-plans/${item.id}`, { method: "DELETE" });
    await refreshPaymentPlans();
    successMessage.value = "付款计划已取消";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "付款计划取消失败";
  }
};
const refreshBusinessAnalysis = async () => {
  if (!canManage("business_analysis")) return;
  businessAnalysisLoading.value = true;
  try {
    businessAnalysis.value = await api<BusinessAnalysis>(`/api/v1/business-analysis?period_month=${encodeURIComponent(businessAnalysisMonth.value)}`);
  } finally {
    businessAnalysisLoading.value = false;
  }
};
const refreshExpenseContractAnalysis = async () => {
  if (!canManage("contracts")) return;
  expenseAnalysisLoading.value = true;
  expenseAnalysisError.value = "";
  try {
    const params = new URLSearchParams();
    if (expenseAnalysisSupplier.value) params.set("supplier_id", String(expenseAnalysisSupplier.value));
    if (expenseAnalysisProject.value) params.set("project_id", String(expenseAnalysisProject.value));
    if (expenseAnalysisStatus.value) params.set("status", expenseAnalysisStatus.value);
    if (expenseAnalysisKeyword.value.trim()) params.set("keyword", expenseAnalysisKeyword.value.trim());
    expenseAnalysis.value = await api<ExpenseContractAnalysis>(`/api/v1/expense-contract-analysis?${params}`);
    if (!expenseAnalysisSupplier.value && !expenseAnalysisProject.value && !expenseAnalysisStatus.value && !expenseAnalysisKeyword.value.trim()) {
      expenseAnalysisSupplierOptions.value = expenseAnalysis.value.suppliers.map(({ id, name }) => ({ id, name }));
      expenseAnalysisProjectOptions.value = [...new Map(expenseAnalysis.value.contracts.map(({ project_id: id, project_name: name }) => [id, { id, name }])).values()];
    }
  } catch (error) {
    expenseAnalysisError.value = error instanceof Error ? error.message : "支出合同分析加载失败";
  } finally {
    expenseAnalysisLoading.value = false;
  }
};
const resetExpenseContractAnalysis = () => {
  expenseAnalysisSupplier.value = 0;
  expenseAnalysisProject.value = 0;
  expenseAnalysisStatus.value = "";
  expenseAnalysisKeyword.value = "";
  expenseAnalysisContract.value = 0;
  expenseAnalysisIssue.value = "";
  void refreshExpenseContractAnalysis();
};
const openExpenseAnalysisContract = (contractId: number) => {
  void openContractDetail({ id: contractId } as ProjectContract);
};
const exportExpenseAnalysis = () => {
  if (!expenseAnalysis.value) return;
  const cell = (value: string | number | null) => {
    const raw = String(value ?? "");
    const safe = typeof value === "number" ? raw : /^[=+@\-\t\r]/.test(raw) ? `'${raw}` : raw;
    return `"${safe.replaceAll('"', '""')}"`;
  };
  const rows = [
    ["供应商", "合同", "项目", "阶段", "阶段金额", "计划付款日", "付款申请时间", "最后审批完成时间", "已付", "审批中", "待付余额"],
    ...visibleExpenseAnalysisStages.value.map((item) => [
      item.supplier_name, item.contract_name, item.project_name, item.name, item.amount,
      item.planned_date || "", item.payment_applied_at || "", item.latest_approval_completed_at || "",
      item.paid_amount, item.pending_amount, item.remaining_amount,
    ]),
  ];
  const blob = new Blob(["\uFEFF", rows.map((row) => row.map(cell).join(",")).join("\r\n")], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `支出合同阶段明细-${applicationDate()}.csv`;
  link.click();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
};
const openPaymentApproval = async (item: Payment) => {
  try {
    selectedPayment.value = await api<Payment>(`/api/v1/payments/${item.id}`);
    await loadCashAttachments("PAYMENT", item.id);
    go("paymentDetail");
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "合同付款单详情加载失败";
  }
};
const resetPaymentForm = () => {
  editingPaymentId.value = null;
  paymentFormOpen.value = false;
  paymentAttachments.value = [];
  paymentAttachmentsLoading.value = false;
  pendingPaymentFiles.value = [];
  Object.assign(paymentForm, {
    contract_id: 0,
    stage_id: null,
    amount: 0,
    amount_without_tax: 0,
    tax_rate: 0,
    tax_amount: 0,
    payment_date: applicationDate(),
    payee_name: "",
    payee_bank_name: "",
    payee_bank_account: "",
    comment: "",
  });
};
const openPaymentForm = async (item: Payment | null = null) => {
  editingPaymentId.value = item?.id ?? null;
  paymentFormOpen.value = true;
  paymentAttachments.value = [];
  pendingPaymentFiles.value = [];
  Object.assign(paymentForm, {
    contract_id: item?.contract_id || 0,
    stage_id: item?.stage_id || null,
    amount: item?.amount || 0,
    amount_without_tax: item?.amount_without_tax ?? item?.amount ?? 0,
    tax_rate: item?.tax_rate ?? 0,
    tax_amount: item?.tax_amount ?? 0,
    payment_date: item?.payment_date || applicationDate(),
    payee_name: item?.payee_name || "",
    payee_bank_name: item?.payee_bank_name || "",
    payee_bank_account: item?.payee_bank_account || "",
    comment: item?.comment || "",
  });
  await refreshCashContractOptions("EXPENSE");
  if (paymentForm.contract_id) await loadContractStages(paymentForm.contract_id);
  if (editingPaymentId.value) await loadCashAttachments("PAYMENT", editingPaymentId.value);
};
const savePayment = async () => {
  syncTaxFields(paymentForm, "net");
  if (
    !paymentForm.contract_id ||
    !paymentForm.stage_id ||
    !paymentForm.payee_name ||
    !paymentForm.payee_bank_name ||
    !paymentForm.payee_bank_account ||
    !paymentForm.amount
  ) {
    errorMessage.value = "请填写支出合同、付款阶段、收款方姓名、收款银行、收款账号和含税金额";
    return;
  }
  if (Number(paymentForm.amount) > paymentStageRemaining.value) {
    errorMessage.value = `本次金额不能超过阶段剩余应付 ${moneyText(paymentStageRemaining.value)}`;
    return;
  }
  try {
    const wasEditing = Boolean(editingPaymentId.value);
    const pendingFiles = [...pendingPaymentFiles.value];
    const url = editingPaymentId.value
      ? `/api/v1/payments/${editingPaymentId.value}`
      : "/api/v1/payments";
    let savedPayment = await api<Payment>(url, {
      method: editingPaymentId.value ? "PATCH" : "POST",
      body: JSON.stringify(paymentForm),
    });
    editingPaymentId.value = savedPayment.id;
    paymentFormOpen.value = true;
    Object.assign(paymentForm, {
      contract_id: savedPayment.contract_id,
      stage_id: savedPayment.stage_id,
      amount: savedPayment.amount,
      payment_date: savedPayment.payment_date,
      payee_name: savedPayment.payee_name,
      payee_bank_name: savedPayment.payee_bank_name || "",
      payee_bank_account: savedPayment.payee_bank_account || "",
      comment: savedPayment.comment || "",
    });
    const failedFiles = pendingFiles.length
      ? await uploadCashFiles("PAYMENT", savedPayment.id, pendingFiles)
      : [];
    pendingPaymentFiles.value = failedFiles;
    if (!failedFiles.length) {
      try {
        savedPayment = await api<Payment>(`/api/v1/payments/${savedPayment.id}/submit`, {
          method: "POST",
        });
      } catch (error) {
        await refreshPayments();
        await loadCashAttachments("PAYMENT", savedPayment.id);
        errorMessage.value = `合同付款单已保存为草稿，但提交审批失败：${error instanceof Error ? error.message : "审批流程配置异常"}`;
        return;
      }
    }
    await refreshPayments();
    await loadCashAttachments("PAYMENT", savedPayment.id);
    successMessage.value = wasEditing ? "合同付款单已更新并重新提交" : "合同付款单已提交审批";
    if (failedFiles.length) {
      successMessage.value = "合同付款单已保存为草稿";
      errorMessage.value = `以下附件上传失败，修复后再提交：${pendingFileNames(failedFiles)}`;
    } else if (pendingFiles.length) {
      successMessage.value += `，已自动上传 ${pendingFiles.length} 个附件`;
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同付款单保存失败";
  }
};
const approvePayment = async (item: Payment) => {
  const isCashier = item.current_node_name === "出纳支付" || !item.current_workflow_instance_id;
  if (!window.confirm(isCashier
    ? `确认支付合同付款单 ${item.payment_no}，并计入项目已付吗？`
    : `确认通过合同付款单 ${item.payment_no} 的“${item.current_node_name || "当前"}”节点吗？`)) return;
  try {
    const updated = await api<Payment>(`/api/v1/payments/${item.id}/approve`, { method: "POST" });
    if (selectedPayment.value?.id === updated.id) selectedPayment.value = updated;
    await refreshPayments();
    successMessage.value = isCashier ? "合同付款单已确认支付" : "当前审批节点已通过";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同付款单审批失败";
  }
};
const rejectPayment = async (item: Payment) => {
  const reason = window.prompt("请输入驳回原因", "");
  if (!reason) return;
  try {
    const updated = await api<Payment>(`/api/v1/payments/${item.id}/reject`, {
      method: "POST",
      body: JSON.stringify({ reason }),
    });
    if (selectedPayment.value?.id === updated.id) selectedPayment.value = updated;
    await refreshPayments();
    successMessage.value = "合同付款单已驳回";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "付款驳回失败";
  }
};
const withdrawPayment = async (item: Payment) => {
  if (!window.confirm(`确定撤回合同付款单 ${item.payment_no}，并恢复为草稿吗？`)) return;
  try {
    const updated = await api<Payment>(`/api/v1/payments/${item.id}/withdraw`, { method: "POST" });
    if (selectedPayment.value?.id === updated.id) selectedPayment.value = updated;
    await refreshPayments();
    successMessage.value = "合同付款单已撤回，可重新编辑提交";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同付款单撤回失败";
  }
};
const reversePayment = async (item: Payment) => {
  if (!window.confirm(`确定冲销合同付款单 ${item.payment_no} 吗？`)) return;
  try {
    await api<Payment>(`/api/v1/payments/${item.id}/reverse`, { method: "POST" });
    await refreshPayments();
    successMessage.value = "合同付款单已冲销";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "付款冲销失败";
  }
};
const deletePayment = async (item: Payment) => {
  if (!window.confirm(`确定删除合同付款单 ${item.payment_no} 吗？`)) return;
  try {
    await api(`/api/v1/payments/${item.id}`, { method: "DELETE" });
    await refreshPayments();
    successMessage.value = "合同付款单已删除";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "合同付款单删除失败";
  }
};
const resetCounterpartyForm = (target: "customers" | "suppliers") => {
  const form = target === "customers" ? customerForm : supplierForm;
  Object.assign(form, {
    code: "",
    name: "",
    short_name: "",
    unified_credit_code: "",
    contact_name: "",
    contact_phone: "",
    contact_email: "",
    address: "",
    office_address: "",
    license_expiry_date: "",
    bank_name: "",
    bank_branch: "",
    bank_account: "",
    invoice_title: "",
    taxpayer_id: "",
    invoice_address: "",
    invoice_phone: "",
    notes: "",
    status: "ACTIVE",
  });
  if (target === "customers") {
    editingCustomerId.value = null;
    customerFormOpen.value = true;
  } else {
    editingSupplierId.value = null;
    supplierFormOpen.value = true;
  }
};
const editCounterparty = (target: "customers" | "suppliers", item: Customer | Supplier) => {
  const form = target === "customers" ? customerForm : supplierForm;
  Object.assign(form, {
    code: item.code,
    name: item.name,
    short_name: item.short_name || "",
    unified_credit_code: item.unified_credit_code || "",
    contact_name: item.contact_name || "",
    contact_phone: item.contact_phone || "",
    contact_email: item.contact_email || "",
    address: item.address || "",
    office_address: item.office_address || "",
    license_expiry_date: item.license_expiry_date || "",
    bank_name: item.bank_name || "",
    bank_branch: item.bank_branch || "",
    bank_account: item.bank_account || "",
    invoice_title: item.invoice_title || "",
    taxpayer_id: item.taxpayer_id || "",
    invoice_address: item.invoice_address || "",
    invoice_phone: item.invoice_phone || "",
    notes: item.notes || "",
    status: item.status,
  });
  if (target === "customers") {
    editingCustomerId.value = item.id;
    customerFormOpen.value = true;
  } else {
    editingSupplierId.value = item.id;
    supplierFormOpen.value = true;
  }
};
const saveCounterparty = async (target: "customers" | "suppliers") => {
  const isCustomer = target === "customers";
  const form = isCustomer ? customerForm : supplierForm;
  if (!form.name) {
    errorMessage.value = "请填写名称";
    return;
  }
  try {
    const editingId = isCustomer ? editingCustomerId.value : editingSupplierId.value;
    const url = editingId
      ? `/api/v1/${target}/${editingId}`
      : `/api/v1/${target}`;
    const payload = {
      ...form,
      license_expiry_date: form.license_expiry_date || null,
    };
    await api<Customer>(url, {
      method: editingId ? "PATCH" : "POST",
      body: JSON.stringify(payload),
    });
    if (isCustomer) {
      customerFormOpen.value = false;
      await refreshCustomers();
    } else {
      supplierFormOpen.value = false;
      await refreshSuppliers();
    }
    successMessage.value = editingId ? "往来单位已更新" : "往来单位已创建";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "往来单位保存失败";
  }
};
const deleteCounterparty = async (target: "customers" | "suppliers", item: Customer | Supplier) => {
  if (!window.confirm(`确定停用“${item.name}”吗？`)) return;
  try {
    await api(`/api/v1/${target}/${item.id}`, { method: "DELETE" });
    if (target === "customers") await refreshCustomers();
    else await refreshSuppliers();
    successMessage.value = "往来单位已停用";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "往来单位删除失败";
  }
};
const boardUrl = () => {
  const params = new URLSearchParams({ data_scope: boardDataScope.value });
  if (boardFilterProject.value) params.set("project_id", String(boardFilterProject.value));
  if (boardFilterType.value) params.set("project_type", boardFilterType.value);
  if (boardFilterStatus.value) params.set("status", boardFilterStatus.value);
  if (boardFilterDepartment.value) params.set("department_id", String(boardFilterDepartment.value));
  if (boardFilterOwner.value) params.set("owner_user_id", String(boardFilterOwner.value));
  if (boardFilterCustomer.value) params.set("customer_id", String(boardFilterCustomer.value));
  return `/api/v1/projects/board?${params.toString()}`;
};
const refreshBoardProjectOptions = async () => {
  boardProjectOptionsLoading.value = true;
  try {
    boardProjectOptions.value = await api<ProjectBoardOption[]>(
      `/api/v1/projects/board/options?data_scope=${boardDataScope.value}`,
    );
    if (
      boardFilterProject.value &&
      !boardProjectOptions.value.some((item) => item.id === boardFilterProject.value)
    ) {
      boardFilterProject.value = 0;
    }
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "项目看板项目选项加载失败";
    boardProjectOptions.value = [];
  } finally {
    boardProjectOptionsLoading.value = false;
  }
};
const changeBoardDataScope = (scope: "OWNED" | "ALL") => {
  if (boardDataScope.value === scope) return;
  boardDataScope.value = scope;
  boardFilterProject.value = 0;
  void refreshProjectBoard();
};
const boardInsightsUrl = () => boardUrl().replace("/api/v1/projects/board?", "/api/v1/projects/board/insights?");
const refreshProjectBoard = async () => {
  if (!canManage("project_board")) return;
  boardLoading.value = true;
  await refreshBoardProjectOptions();
  try {
    projectBoardRows.value = await api<ProjectBoardRow[]>(boardUrl());
  } finally {
    boardLoading.value = false;
  }
  try {
    projectBoardInsightsData.value = await api<ProjectBoardInsights>(boardInsightsUrl());
  } catch {
    projectBoardInsightsData.value = null;
  }
  await nextTick();
  await renderBoardCharts();
};
const boardTotals = computed(() => {
  const rows = projectBoardRows.value;
  return rows.reduce(
    (total, row) => ({
      contract_income: total.contract_income + Number(row.contract_income || 0),
      contract_expense: total.contract_expense + Number(row.contract_expense || 0),
      received: total.received + Number(row.received || 0),
      paid: total.paid + Number(row.paid || 0),
      receivable: total.receivable + Number(row.receivable || 0),
      payable: total.payable + Number(row.payable || 0),
      gross_profit: total.gross_profit + Number(row.gross_profit || 0),
      budget_days: total.budget_days + Number(row.budget_days || 0),
      actual_days: total.actual_days + Number(row.actual_days || 0),
      budget_cost: total.budget_cost + Number(row.budget_cost || 0),
      actual_cost: total.actual_cost + Number(row.actual_cost || 0),
      actual_contract_cost: total.actual_contract_cost + Number(row.actual_contract_cost || 0),
      actual_expense_cost: total.actual_expense_cost + Number(row.actual_expense_cost || 0),
      personnel_cost: total.personnel_cost + Number(row.personnel_cost || 0),
      expense_budget: total.expense_budget + Number(row.expense_budget || 0),
      expense_budget_remaining: total.expense_budget_remaining + Number(row.expense_budget_remaining || 0),
    }),
    {
      contract_income: 0,
      contract_expense: 0,
      received: 0,
      paid: 0,
      receivable: 0,
      payable: 0,
      gross_profit: 0,
      budget_days: 0,
      actual_days: 0,
      budget_cost: 0,
      actual_cost: 0,
      actual_contract_cost: 0,
      actual_expense_cost: 0,
      personnel_cost: 0,
      expense_budget: 0,
      expense_budget_remaining: 0,
    },
  );
});
const boardMarginRate = computed(() =>
  boardTotals.value.received > 0
    ? `${((boardTotals.value.gross_profit / boardTotals.value.received) * 100).toFixed(1)}%`
    : "—",
);
const boardCostRate = computed(() =>
  boardTotals.value.budget_cost > 0
    ? `${((boardTotals.value.actual_cost / boardTotals.value.budget_cost) * 100).toFixed(1)}%`
    : "—",
);
const boardExpenseRate = computed(() =>
  boardTotals.value.expense_budget > 0
    ? `${(((boardTotals.value.actual_contract_cost + boardTotals.value.actual_expense_cost) / boardTotals.value.expense_budget) * 100).toFixed(1)}%`
    : "—",
);
const boardExportUrl = () => {
  const params = new URLSearchParams({ data_scope: boardDataScope.value });
  if (boardFilterProject.value) params.set("project_id", String(boardFilterProject.value));
  if (boardFilterType.value) params.set("project_type", boardFilterType.value);
  if (boardFilterStatus.value) params.set("status", boardFilterStatus.value);
  if (boardFilterDepartment.value) params.set("department_id", String(boardFilterDepartment.value));
  if (boardFilterOwner.value) params.set("owner_user_id", String(boardFilterOwner.value));
  if (boardFilterCustomer.value) params.set("customer_id", String(boardFilterCustomer.value));
  return `/api/v1/reports/projects/export?${params.toString()}`;
};
const exportProjectBoard = async () => {
  try {
    const response = await fetch(boardExportUrl(), {
      headers: authHeaders(),
      credentials: "include",
    });
    if (!response.ok) {
      clearAuthOnUnauthorized(response.status);
      const body = await response.json().catch(() => ({}));
      throw new Error(body.detail || `导出失败（${response.status}）`);
    }
    const blob = await response.blob();
    const disposition = response.headers.get("Content-Disposition") || "";
    const match = /filename="?([^";]+)"?/.exec(disposition);
    const filename = match?.[1] || `xinye-project-board-${applicationDate()}.csv`;
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = filename;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    URL.revokeObjectURL(url);
    successMessage.value = "项目看板明细已导出";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "项目看板导出失败";
  }
};
const openProjectBoardWarning = (warning: ProjectBoardInsights["warning_items"][number]) => {
  if (warning.source_type === "RECEIPT" && warning.project_id && canManage("receipts")) {
    receiptFilterProject.value = warning.project_id;
    go("projectReceipts");
    return;
  }
  if (warning.source_type === "PAYMENT" && warning.project_id && canManage("payments")) {
    paymentFilterProject.value = warning.project_id;
    go("projectPayments");
    return;
  }
  if (warning.project_id) {
    void openProjectDetail({ id: warning.project_id } as Project).then(() => {
      if (warning.source_type === "CONTRACT_STAGE") projectDetailTab.value = "finance";
    });
    return;
  }
  errorMessage.value = "该预警暂时没有可下钻的业务来源";
};
const renderBoardCharts = async () => {
  await nextTick();
  disposeCharts();
  if (page.value !== "projectBoard") return;
  const chartText = "#344054";
  const chartMuted = "#667085";
  const grid = { left: 12, right: 18, top: 24, bottom: 30, containLabel: true };
  const makeChart = (
    element: HTMLElement | null,
    option: EChartsOption,
    onClick?: (params: { name?: string; dataIndex?: number }) => void,
  ) => {
    if (!element) return;
    element.innerHTML = "";
    const chart = init(element);
    chart.setOption(option);
    if (onClick) chart.on("click", onClick);
    chartInstances.push(chart);
  };
  const rows = projectBoardRows.value.slice(0, 10).reverse();
  makeChart(boardChartEl.value, {
    color: ["#0f766e", "#d97706"],
    tooltip: { trigger: "axis", valueFormatter: (value: number) => moneyText(value) },
    legend: { data: ["已收", "已付"], bottom: 0, textStyle: { color: chartMuted } },
    grid,
    xAxis: { type: "value", axisLabel: { color: chartMuted }, splitLine: { lineStyle: { color: "#e4e7ec" } } },
    yAxis: { type: "category", data: rows.map((row) => row.name), axisLabel: { color: chartText, width: 140, overflow: "truncate" } },
    series: [
      { name: "已收", type: "bar", data: rows.map((row) => row.received), barMaxWidth: 14 },
      { name: "已付", type: "bar", data: rows.map((row) => row.paid), barMaxWidth: 14 },
    ],
  }, (params) => {
    const project = projectBoardRows.value.find((item) => item.name === params.name);
    if (project) void openProjectDetail({ id: project.id } as Project);
  });
  const profitRows = projectBoardRows.value
    .slice()
    .sort((a, b) => b.gross_profit - a.gross_profit)
    .slice(0, 8)
    .reverse();
  makeChart(boardProfitChartEl.value, {
    color: ["#15803d", "#b91c1c"],
    tooltip: { trigger: "axis", valueFormatter: (value: number) => moneyText(value) },
    grid,
    xAxis: { type: "value", axisLabel: { color: chartMuted }, splitLine: { lineStyle: { color: "#e4e7ec" } } },
    yAxis: { type: "category", data: profitRows.map((row) => row.name), axisLabel: { color: chartText, width: 140, overflow: "truncate" } },
    series: [
      {
        name: "毛利",
        type: "bar",
        data: profitRows.map((row) => row.gross_profit),
        barMaxWidth: 20,
        itemStyle: {
          color: (params: { value?: number }) => Number(params.value) >= 0 ? "#15803d" : "#b91c1c",
        },
        label: { show: true, position: "right", color: chartText, formatter: (params: { value?: number }) => moneyText(params.value) },
      },
    ],
  }, (params) => {
    const project = profitRows.find((item) => item.name === params.name);
    if (project) void openProjectDetail({ id: project.id } as Project);
  });
  const insights = projectBoardInsightsData.value;
  if (!insights) return;
  makeChart(boardTrendChartEl.value, {
    color: ["#0f766e", "#d97706"],
    tooltip: { trigger: "axis", valueFormatter: (value: number) => moneyText(value) },
    legend: { data: ["已收", "已付"], bottom: 0, textStyle: { color: chartMuted } },
    grid: { left: 12, right: 18, top: 24, bottom: 44, containLabel: true },
    xAxis: { type: "category", data: insights.trend.map((item) => item.month.slice(5)), axisLabel: { color: chartMuted } },
    yAxis: { type: "value", axisLabel: { color: chartMuted }, splitLine: { lineStyle: { color: "#e4e7ec" } } },
    series: [
      { name: "已收", type: "line", smooth: true, data: insights.trend.map((item) => item.received) },
      { name: "已付", type: "line", smooth: true, data: insights.trend.map((item) => item.paid) },
    ],
  });
  const makeAgingChart = (element: HTMLElement | null, title: string, values: ProjectBoardAgingBucket[], color: string) => {
    makeChart(element, {
      color: [color],
      tooltip: { trigger: "axis", valueFormatter: (value: number) => moneyText(value), formatter: (params: unknown) => {
        const item = Array.isArray(params) ? params[0] as { axisValue?: string; value?: number } : {};
        const bucket = values.find((entry) => entry.name === item.axisValue);
        return `${title} · ${item.axisValue || ""}<br>${moneyText(item.value)}${bucket?.items.length ? `<br>点击查看 ${bucket.items.length} 个项目阶段` : ""}`;
      } },
      grid: { left: 12, right: 18, top: 14, bottom: 30, containLabel: true },
      xAxis: { type: "category", data: values.map((item) => item.name), axisLabel: { color: chartMuted, interval: 0 } },
      yAxis: { type: "value", axisLabel: { color: chartMuted }, splitLine: { lineStyle: { color: "#e4e7ec" } } },
      series: [{ name: title, type: "bar", data: values.map((item) => item.amount), barMaxWidth: 24, label: { show: true, position: "top", color: chartText, formatter: (params: { value?: number }) => moneyText(params.value) } }],
    }, (params) => {
      const bucket = values.find((entry) => entry.name === params.name);
      if (bucket) openBoardAgingBucket(title, bucket);
    });
  };
  makeAgingChart(boardReceivableAgingChartEl.value, "应收未收", insights.receivable_aging, "#d97706");
  makeAgingChart(boardPayableAgingChartEl.value, "应付未付", insights.payable_aging, "#b91c1c");
};
const refreshProjectFinance = async () => {
  if (!selectedManagedProject.value) return;
  const projectId = selectedManagedProject.value.id;
  projectAnalysisLoading.value = true;
  projectAnalysisError.value = "";
  try {
    projectFinance.value = await api<ProjectFinance>(
      `/api/v1/projects/${projectId}/finance`,
    );
  } catch (error) {
    projectFinance.value = null;
  }
  try {
    projectAnalysis.value = await api<ProjectAnalysis>(
      `/api/v1/projects/${projectId}/analysis`,
    );
  } catch (error) {
    projectAnalysis.value = null;
    projectAnalysisError.value =
      error instanceof Error ? error.message : "项目经营分析加载失败";
  } finally {
    projectAnalysisLoading.value = false;
  }
  if (canManage("contracts") || canManage("receipts") || canManage("payments")) {
    try {
      projectContracts.value = await api<ProjectContract[]>(
        `/api/v1/contracts?project_id=${projectId}`,
      );
    } catch {
      projectContracts.value = [];
    }
  } else {
    projectContracts.value = [];
  }
  const [detailReceipts, detailPayments] = await Promise.all([
    canManage("receipts")
      ? api<Receipt[]>(`/api/v1/receipts?project_id=${projectId}`).catch(() => [])
      : Promise.resolve([] as Receipt[]),
    canManage("payments")
      ? api<Payment[]>(`/api/v1/payments?project_id=${projectId}`).catch(() => [])
      : Promise.resolve([] as Payment[]),
  ]);
  projectDetailReceipts.value = detailReceipts;
  projectDetailPayments.value = detailPayments;
};
const adminWorklogUrl = () => {
  const params = new URLSearchParams();
  params.set("page", String(adminPage.value));
  params.set("page_size", String(adminPageSize.value));
  if (adminPeriodStart.value)
    params.set("period_start", adminPeriodStart.value);
  if (adminPeriodEnd.value) params.set("period_end", adminPeriodEnd.value);
  if (adminDepartment.value)
    params.set("department_name", adminDepartment.value);
  if (adminUserId.value) params.set("user_id", String(adminUserId.value));
  if (adminProjectId.value) params.set("project_id", String(adminProjectId.value));
  if (adminStatus.value) params.set("status", adminStatus.value);
  return `/api/v1/admin/worklogs?${params.toString()}`;
};
const adminWorklogExportUrl = () => {
  const params = new URLSearchParams();
  if (adminPeriodStart.value)
    params.set("period_start", adminPeriodStart.value);
  if (adminPeriodEnd.value) params.set("period_end", adminPeriodEnd.value);
  if (adminDepartment.value)
    params.set("department_name", adminDepartment.value);
  if (adminUserId.value) params.set("user_id", String(adminUserId.value));
  if (adminProjectId.value) params.set("project_id", String(adminProjectId.value));
  if (adminStatus.value) params.set("status", adminStatus.value);
  return `/api/v1/admin/worklogs/export?${params.toString()}`;
};
const refreshAdminWorklogs = async () => {
  if (!canManage("worklogs")) return;
  adminLoading.value = true;
  try {
    const result = await api<AdminWorklogList>(adminWorklogUrl());
    adminWorklogs.value = result.items;
    adminWorklogTotal.value = result.total;
    adminPage.value = result.page;
    adminPageSize.value = result.page_size;
    adminPageCount.value = result.page_count;
    adminSummary.value = result.summary;
    adminDepartmentOptions.value = result.department_options;
  } finally {
    adminLoading.value = false;
  }
};
const queryAdminWorklogs = async () => {
  if (
    adminPeriodStart.value &&
    adminPeriodEnd.value &&
    adminPeriodStart.value > adminPeriodEnd.value
  ) {
    errorMessage.value = "工时开始日期不能晚于结束日期";
    return;
  }
  try {
    adminPage.value = 1;
    await refreshAdminWorklogs();
    errorMessage.value = "";
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "工时管理查询失败";
  }
};
const exportAdminWorklogs = async () => {
  if (
    adminPeriodStart.value &&
    adminPeriodEnd.value &&
    adminPeriodStart.value > adminPeriodEnd.value
  ) {
    errorMessage.value = "工时开始日期不能晚于结束日期";
    return;
  }
  try {
    exportReadyUrl.value = "";
    const response = await fetch(adminWorklogExportUrl(), {
      headers: authHeaders(),
      credentials: "include",
    });
    if (!response.ok) {
      clearAuthOnUnauthorized(response.status);
      const body = await response.json().catch(() => ({}));
      throw new Error(body.detail || `导出失败（${response.status}）`);
    }
    const blob = await response.blob();
    const disposition = response.headers.get("Content-Disposition") || "";
    const filename =
      disposition.match(/filename="?([^";]+)"?/)?.[1] ||
      `xinye-worklog-ledger-${adminPeriodStart.value || "start"}-${adminPeriodEnd.value || "end"}.csv`;
    const objectUrl = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = objectUrl;
    anchor.download = decodeURIComponent(filename);
    anchor.style.display = "none";
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
    exportReadyUrl.value = adminWorklogExportUrl();
    successMessage.value =
      "工时台账明细已生成，若飞书未弹出下载，请查看飞书浏览器的下载列表";
  } catch (error) {
    exportReadyUrl.value = "";
    errorMessage.value =
      error instanceof Error ? error.message : "工时台账导出失败";
  }
};
const monthlyLedgerUrl = () => {
  const params = new URLSearchParams();
  if (monthlyLedgerMonth.value) params.set("month", monthlyLedgerMonth.value);
  if (monthlyLedgerProjectKeyword.value.trim())
    params.set("project_keyword", monthlyLedgerProjectKeyword.value.trim());
  if (monthlyLedgerProjectType.value)
    params.set("project_type", monthlyLedgerProjectType.value);
  if (monthlyLedgerProjectStatus.value)
    params.set("project_status", monthlyLedgerProjectStatus.value);
  if (monthlyLedgerDepartment.value)
    params.set("department_name", monthlyLedgerDepartment.value);
  if (monthlyLedgerOwnerId.value)
    params.set("owner_user_id", String(monthlyLedgerOwnerId.value));
  return `/api/v1/worklogs/monthly-ledger?${params.toString()}`;
};
const monthlyLedgerExportUrl = (mode: "summary" | "details", projectId = 0) => {
  const params = new URLSearchParams();
  params.set("mode", mode);
  if (monthlyLedgerMonth.value) params.set("month", monthlyLedgerMonth.value);
  if (mode === "details") {
    params.set("project_id", String(projectId || monthlyLedgerDetails.value?.project_id || 0));
  } else {
    if (monthlyLedgerProjectKeyword.value.trim())
      params.set("project_keyword", monthlyLedgerProjectKeyword.value.trim());
    if (monthlyLedgerProjectType.value)
      params.set("project_type", monthlyLedgerProjectType.value);
    if (monthlyLedgerProjectStatus.value)
      params.set("project_status", monthlyLedgerProjectStatus.value);
    if (monthlyLedgerDepartment.value)
      params.set("department_name", monthlyLedgerDepartment.value);
    if (monthlyLedgerOwnerId.value)
      params.set("owner_user_id", String(monthlyLedgerOwnerId.value));
  }
  return `/api/v1/worklogs/monthly-ledger/export?${params.toString()}`;
};
const downloadCsv = async (url: string, fallbackFilename: string, successText: string) => {
  exportReadyUrl.value = "";
  const response = await fetch(url, {
    headers: authHeaders(),
    credentials: "include",
  });
  if (!response.ok) {
    clearAuthOnUnauthorized(response.status);
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || `导出失败（${response.status}）`);
  }
  const blob = await response.blob();
  const disposition = response.headers.get("Content-Disposition") || "";
  const filename = disposition.match(/filename="?([^";]+)"?/)?.[1] || fallbackFilename;
  const objectUrl = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = objectUrl;
  anchor.download = decodeURIComponent(filename);
  anchor.style.display = "none";
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
  exportReadyUrl.value = url;
  successMessage.value = successText;
};
const refreshMonthlyLedger = async () => {
  if (!canManage("worklogs")) return;
  monthlyLedgerLoading.value = true;
  try {
    const result = await api<WorklogMonthlyLedgerList>(monthlyLedgerUrl());
    monthlyLedgerItems.value = result.items;
    monthlyLedgerDepartmentOptions.value = result.department_options;
    monthlyLedgerSummary.value = {
      total_projects: result.total_projects,
      total_days: result.total_days,
      approved_days: result.approved_days,
      pending_days: result.pending_days,
      rejected_days: result.rejected_days,
    };
    if (
      monthlyLedgerDetails.value &&
      !result.items.some((item) => item.project_id === monthlyLedgerDetails.value?.project_id)
    ) {
      monthlyLedgerDetails.value = null;
    }
  } finally {
    monthlyLedgerLoading.value = false;
  }
};
const queryMonthlyLedger = async () => {
  try {
    monthlyLedgerDetails.value = null;
    await refreshMonthlyLedger();
    errorMessage.value = "";
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "工时月度台账查询失败";
  }
};
const openMonthlyLedgerDetails = async (item: WorklogMonthlyLedgerItem) => {
  monthlyLedgerDetailLoading.value = true;
  try {
    const params = new URLSearchParams();
    if (monthlyLedgerMonth.value) params.set("month", monthlyLedgerMonth.value);
    const result = await api<WorklogMonthlyLedgerDetails>(
      `/api/v1/worklogs/monthly-ledger/${item.project_id}/details?${params.toString()}`,
    );
    monthlyLedgerDetails.value = result;
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "项目工时明细加载失败";
  } finally {
    monthlyLedgerDetailLoading.value = false;
  }
};
const monthLabelText = (value: string | null | undefined) => {
  if (!value) return "";
  const match = value.match(/^(\d{4})-(\d{2})$/);
  return match ? `${match[1]}年${Number(match[2])}月` : value;
};
const worklogHoursText = (days: number | null | undefined) => {
  const hours = Math.round(Number(days || 0) * 8 * 100) / 100;
  return `${hours.toLocaleString("zh-CN", { maximumFractionDigits: 2 })} 小时`;
};
const openMonthlyLedgerPrint = async (item: WorklogMonthlyLedgerItem) => {
  monthlyLedgerPrintOpen.value = true;
  monthlyLedgerPrintLoading.value = true;
  monthlyLedgerPrintData.value = null;
  try {
    const params = new URLSearchParams();
    if (monthlyLedgerMonth.value) params.set("month", monthlyLedgerMonth.value);
    monthlyLedgerPrintData.value = await api<WorklogMonthlyLedgerPrintView>(
      `/api/v1/worklogs/monthly-ledger/${item.project_id}/print?${params.toString()}`,
    );
  } catch (error) {
    monthlyLedgerPrintOpen.value = false;
    errorMessage.value =
      error instanceof Error ? error.message : "项目月度工时打印表加载失败";
  } finally {
    monthlyLedgerPrintLoading.value = false;
  }
};
const closeMonthlyLedgerPrint = () => {
  monthlyLedgerPrintOpen.value = false;
  monthlyLedgerPrintData.value = null;
};
const printMonthlyLedger = () => {
  window.print();
};
const exportMonthlyLedgerSummary = async () => {
  try {
    await downloadCsv(
      monthlyLedgerExportUrl("summary"),
      `xinye-worklog-monthly-ledger-summary-${monthlyLedgerMonth.value || "current"}.csv`,
      "工时月度台账汇总已生成",
    );
  } catch (error) {
    exportReadyUrl.value = "";
    errorMessage.value =
      error instanceof Error ? error.message : "工时月度台账导出失败";
  }
};
const exportMonthlyLedgerDetails = async () => {
  if (!monthlyLedgerDetails.value) return;
  try {
    await downloadCsv(
      monthlyLedgerExportUrl("details", monthlyLedgerDetails.value.project_id),
      `xinye-worklog-monthly-ledger-details-${monthlyLedgerMonth.value}-${monthlyLedgerDetails.value.project_id}.csv`,
      "项目月度工时明细已生成",
    );
  } catch (error) {
    exportReadyUrl.value = "";
    errorMessage.value =
      error instanceof Error ? error.message : "项目月度工时明细导出失败";
  }
};
const changeAdminPage = async (nextPage: number) => {
  if (
    nextPage < 1 ||
    nextPage > adminPageCount.value ||
    nextPage === adminPage.value
  )
    return;
  adminPage.value = nextPage;
  await refreshAdminWorklogs();
};
const changeAdminPageSizeMode = async () => {
  if (adminPageSizeMode.value !== "custom")
    adminPageSize.value = Number(adminPageSizeMode.value);
  adminPageSize.value = Math.min(
    200,
    Math.max(1, Number(adminPageSize.value) || 20),
  );
  adminPage.value = 1;
  await queryAdminWorklogs();
};
const changeAdminCustomPageSize = async () => {
  adminPageSize.value = Math.min(
    200,
    Math.max(1, Number(adminPageSize.value) || 20),
  );
  adminPage.value = 1;
  await queryAdminWorklogs();
};
const adminPermissionUrl = () => {
  const params = new URLSearchParams();
  if (adminPermissionKeyword.value.trim())
    params.set("keyword", adminPermissionKeyword.value.trim());
  const query = params.toString();
  return `/api/v1/admin/permissions${query ? `?${query}` : ""}`;
};
const refreshAdminPermissions = async () => {
  if (!canManage("admins")) return;
  adminPermissionLoading.value = true;
  try {
    const [rolesResult, menusResult, usersResult] = await Promise.all([
      api<{ items: RbacRole[]; total: number }>("/api/v1/admin/roles"),
      api<RbacMenu[]>("/api/v1/admin/menus"),
      api<{ items: RbacUserRole[]; total: number }>(
        `/api/v1/admin/user-roles${rbacUserKeyword.value.trim() ? `?keyword=${encodeURIComponent(rbacUserKeyword.value.trim())}` : ""}`,
      ),
    ]);
    rbacRoles.value = rolesResult.items;
    rbacMenus.value = menusResult;
    rbacUserRoles.value = usersResult.items;
    if (!rbacActiveRoleId.value && rbacRoles.value[0])
      rbacActiveRoleId.value = rbacRoles.value[0].id;
    if (rbacActiveRoleId.value)
      await loadRbacRolePermissions(rbacActiveRoleId.value);
  } finally {
    adminPermissionLoading.value = false;
  }
};
const rbacActionLabels: Record<string, string> = {
  VIEW: "查看",
  CREATE: "新增",
  UPDATE: "修改",
  EDIT: "编辑",
  DELETE: "删除",
  APPROVE: "审批",
  EXPORT: "导出",
  IMPORT: "导入",
  UPLOAD: "上传",
  DOWNLOAD: "下载",
  SYNC: "同步",
  RETRY: "重试",
  CONFIGURE: "配置",
  PUBLISH: "发布",
  DISABLE: "停用",
  REVERSE: "冲销",
};
const rbacScopeLabels: Record<string, string> = {
  SELF: "仅本人",
  OWNED_PROJECTS: "负责项目",
  DEPARTMENT_AND_CHILDREN: "本部门及下级",
  ALL: "全部数据",
};
const rbacRoleById = (roleId: number) =>
  rbacRoles.value.find((role) => role.id === roleId) || null;
const rbacPermissionRow = (menuCode: string) =>
  rbacRolePermissions.value?.permissions.find(
    (item) => item.menu_code === menuCode,
  );
const rbacScopeRow = (resource: string): RbacScopeInput => {
  const current = rbacRolePermissions.value?.scopes.find(
    (item) => item.resource === resource,
  );
  return (
    current || {
      resource,
      scope_type: "OWNED_PROJECTS",
      department_id: null,
    }
  );
};
const rbacHasAction = (menuCode: string, action: string) =>
  rbacPermissionRow(menuCode)?.actions.includes(action) || false;
const toggleRbacAction = (menu: RbacMenu, action: string) => {
  if (rbacRoleById(rbacActiveRoleId.value)?.is_builtin) return;
  const permissions = rbacRolePermissions.value?.permissions || [];
  let row = permissions.find((item) => item.menu_code === menu.code);
  if (!row) {
    row = { menu_code: menu.code, actions: [] };
    permissions.push(row);
  }
  row.actions = row.actions.includes(action)
    ? row.actions.filter((item) => item !== action)
    : [...row.actions, action];
  if (!row.actions.length)
    rbacRolePermissions.value!.permissions = permissions.filter(
      (item) => item.menu_code !== menu.code,
    );
};
const setRbacScope = (menuCode: string, value: string) => {
  if (!rbacRolePermissions.value) return;
  const scopes = rbacRolePermissions.value.scopes.filter(
    (item) => item.resource !== menuCode,
  );
  scopes.push({
    resource: menuCode,
    scope_type: value as RbacScopeInput["scope_type"],
    department_id: null,
  });
  rbacRolePermissions.value.scopes = scopes;
};
const setRbacScopeDepartment = (menuCode: string, value: number) => {
  if (!rbacRolePermissions.value) return;
  const row = rbacScopeRow(menuCode);
  const scopes = rbacRolePermissions.value.scopes.filter(
    (item) => item.resource !== menuCode,
  );
  scopes.push({ ...row, scope_type: "DEPARTMENT_AND_CHILDREN", department_id: value });
  rbacRolePermissions.value.scopes = scopes;
};
const loadRbacRolePermissions = async (roleId: number) => {
  if (!roleId) return;
  rbacRoleLoading.value = true;
  try {
    rbacRolePermissions.value = await api<RbacRolePermissions>(
      `/api/v1/admin/roles/${roleId}/permissions`,
    );
  } finally {
    rbacRoleLoading.value = false;
  }
};
const selectRbacRole = async (roleId: number) => {
  rbacActiveRoleId.value = roleId;
  await loadRbacRolePermissions(roleId);
};
const openRbacRoleForm = (role?: RbacRole) => {
  rbacRoleEditingId.value = role?.id || null;
  Object.assign(rbacRoleForm, {
    code: role?.code || `custom_${Date.now()}`,
    name: role?.name || "",
    description: role?.description || "",
    is_active: role?.is_active ?? true,
  });
  rbacRoleFormOpen.value = true;
};
const resetRbacRoleForm = () => {
  rbacRoleFormOpen.value = false;
  rbacRoleEditingId.value = null;
};
const saveRbacRole = async () => {
  if (!rbacRoleForm.name.trim()) {
    errorMessage.value = "请输入角色名称";
    return;
  }
  rbacRoleSaving.value = true;
  try {
    if (rbacRoleEditingId.value) {
      await api<RbacRole>(`/api/v1/admin/roles/${rbacRoleEditingId.value}`, {
        method: "PATCH",
        body: JSON.stringify({
          name: rbacRoleForm.name,
          description: rbacRoleForm.description || null,
          is_active: rbacRoleForm.is_active,
        }),
      });
    } else {
      await api<RbacRole>("/api/v1/admin/roles", {
        method: "POST",
        body: JSON.stringify(rbacRoleForm),
      });
    }
    resetRbacRoleForm();
    await refreshAdminPermissions();
    successMessage.value = "角色已保存";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "角色保存失败";
  } finally {
    rbacRoleSaving.value = false;
  }
};
const saveRbacRolePermissions = async () => {
  if (!rbacActiveRoleId.value || rbacRoleById(rbacActiveRoleId.value)?.is_builtin) return;
  rbacRoleSaving.value = true;
  try {
    const permissions = rbacRolePermissions.value?.permissions || [];
    const scopes = permissions.map((item) => {
      const scope = rbacScopeRow(item.menu_code);
      return {
        resource: item.menu_code,
        scope_type: scope.scope_type,
        department_id: scope.scope_type === "DEPARTMENT_AND_CHILDREN" ? scope.department_id : null,
      };
    });
    await api<RbacRolePermissions>(
      `/api/v1/admin/roles/${rbacActiveRoleId.value}/permissions`,
      { method: "PATCH", body: JSON.stringify({ permissions, scopes }) },
    );
    await refreshAdminPermissions();
    successMessage.value = "角色菜单与操作权限已保存";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "权限保存失败";
  } finally {
    rbacRoleSaving.value = false;
  }
};
const openRbacUserRoleForm = (item: RbacUserRole) => {
  rbacUserRoleForm.user_id = item.user_id;
  rbacUserRoleForm.role_ids = [...item.role_ids];
  const scope = item.data_scopes.projects || item.data_scopes.project_board;
  rbacUserRoleForm.scope_type = (scope as RbacScopeInput["scope_type"]) || "OWNED_PROJECTS";
  rbacUserRoleForm.scope_department_id = null;
  rbacUserRoleFormOpen.value = true;
};
const resetRbacUserRoleForm = () => {
  rbacUserRoleFormOpen.value = false;
  rbacUserRoleForm.user_id = 0;
  rbacUserRoleForm.role_ids = [];
  rbacUserRoleForm.scope_type = "OWNED_PROJECTS";
  rbacUserRoleForm.scope_department_id = null;
};
const saveRbacUserRoles = async () => {
  if (!rbacUserRoleForm.user_id) return;
  if (rbacUserRoleForm.scope_type === "DEPARTMENT_AND_CHILDREN" && !rbacUserRoleForm.scope_department_id) {
    errorMessage.value = "请选择数据范围部门";
    return;
  }
  rbacUserRoleSaving.value = true;
  try {
    const resources = ["projects", "contracts", "receipts", "payments", "project_board", "counterparties", "worklogs", "reports", "cash_approval"];
    await api<RbacUserRole>(`/api/v1/admin/users/${rbacUserRoleForm.user_id}/roles`, {
      method: "PUT",
      body: JSON.stringify({
        role_ids: rbacUserRoleForm.role_ids,
        scopes: resources.map((resource) => ({ resource, scope_type: rbacUserRoleForm.scope_type, department_id: rbacUserRoleForm.scope_type === "DEPARTMENT_AND_CHILDREN" ? rbacUserRoleForm.scope_department_id : null })),
      }),
    });
    resetRbacUserRoleForm();
    await refreshAdminPermissions();
    successMessage.value = "人员角色授权已保存";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "人员授权保存失败";
  } finally {
    rbacUserRoleSaving.value = false;
  }
};
const viewRbacEffectivePermissions = async (item: RbacUserRole) => {
  rbacEffectiveLoading.value = true;
  rbacEffectiveOpen.value = true;
  try {
    rbacEffective.value = await api<EffectivePermissionView>(
      `/api/v1/admin/users/${item.user_id}/effective-permissions`,
    );
  } catch (error) {
    rbacEffectiveOpen.value = false;
    errorMessage.value = error instanceof Error ? error.message : "权限预览失败";
  } finally {
    rbacEffectiveLoading.value = false;
  }
};
const refreshAdminConfiguration = async () => {
  if (!canManage("configuration")) return;
  configurationLoading.value = true;
  classificationLoading.value = true;
  orgApprovalLoading.value = true;
  workCalendarLoading.value = true;
  try {
    const [result, classifications, orgApproval, workCalendar] = await Promise.all([
      api<ConfigCatalog>("/api/v1/admin/config/options"),
      api<ClassificationCatalog>("/api/v1/admin/config/classifications").catch(
        () => null,
      ),
      api<OrgApprovalConfig>("/api/v1/admin/org-approval-config").catch(
        () => null,
      ),
      api<{ items: WorkCalendarDay[] }>(
        `/api/v1/admin/work-calendar?year=${workCalendarYear.value}`,
      ).catch(() => null),
    ]);
    adminConfigOptions.value = result.options;
    if (classifications) classificationCatalog.value = classifications;
    if (orgApproval) orgApprovalConfig.value = orgApproval;
    if (workCalendar) adminWorkCalendarItems.value = workCalendar.items;
  } finally {
    configurationLoading.value = false;
    classificationLoading.value = false;
    orgApprovalLoading.value = false;
    workCalendarLoading.value = false;
  }
};
const configCategoryLabel = (category: string) =>
  ({
    project_stage: "项目阶段",
    work_type: "工时类型",
    work_status: "工作状态",
    project_status: "项目状态",
    project_category: "项目大类",
    project_sub_category: "项目小类",
  })[category] || category;
const filteredOrgApprovalDepartments = computed(() => {
  const keyword = orgApprovalDepartmentKeyword.value.trim().toLowerCase();
  if (!keyword) return orgApprovalConfig.value.departments;
  return orgApprovalConfig.value.departments.filter((item) =>
    `${item.path} ${item.manager_name || ""}`.toLowerCase().includes(keyword),
  );
});
const filteredOrgApprovalUsers = computed(() => {
  const keyword = orgApprovalUserKeyword.value.trim().toLowerCase();
  if (!keyword) return orgApprovalConfig.value.users;
  return orgApprovalConfig.value.users.filter((item) =>
    `${item.name} ${item.department_path} ${item.supervisor_name || ""}`.toLowerCase().includes(keyword),
  );
});
const orgApprovalPersonOptions = computed(() => {
  if (orgApprovalConfig.value.users.length) {
    return orgApprovalConfig.value.users.map((item) => ({
      id: item.id,
      name: item.name,
      department_name: item.department_path,
    }));
  }
  return demoUsers.value;
});
const saveDepartmentManager = async (item: OrgApprovalDepartment) => {
  try {
    await api(`/api/v1/admin/departments/${item.id}/manager`, {
      method: "PATCH",
      body: JSON.stringify({ manager_user_id: item.manager_user_id || null }),
    });
    successMessage.value = "部门负责人已保存";
    await refreshAdminConfiguration();
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "部门负责人保存失败";
  }
};
const saveUserSupervisor = async (item: OrgApprovalUser) => {
  try {
    await api(`/api/v1/admin/users/${item.id}/supervisor`, {
      method: "PATCH",
      body: JSON.stringify({ supervisor_user_id: item.supervisor_user_id || null }),
    });
    successMessage.value = "直属上级已保存";
    await refreshAdminConfiguration();
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "直属上级保存失败";
  }
};
const saveMarketDepartment = async () => {
  try {
    await api("/api/v1/admin/org-approval-config/market-department", {
      method: "PATCH",
      body: JSON.stringify({
        department_id: orgApprovalConfig.value.market_department_id || null,
      }),
    });
    successMessage.value = "市场部门已保存";
    await refreshAdminConfiguration();
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "市场部门保存失败";
  }
};
/* 项目分类与成本分类改用树形卡片维护，不出现在左侧扁平静态列表里 */
const classificationCategories = ["project_category", "project_sub_category"];
const classificationTreeKeys = ["project_category"] as const;
const flatConfigCategories = computed(() =>
  Object.keys(adminConfigOptions.value).filter(
    (category) => !classificationCategories.includes(category),
  ),
);
// 配置分类被下线或后端未返回时，把左侧选中项收敛到第一个可用分类，避免出现空白列表。
watch(flatConfigCategories, (categories) => {
  if (!categories.length) return;
  if (!categories.includes(configurationCategory.value)) {
    configurationCategory.value = categories[0];
  }
});
const visibleClassificationTree = computed(
  () => classificationCatalog.value[classificationTreeKey.value] || [],
);
const classificationTreeLabel = (key: "project_category") =>
  key === "project_category" ? "项目分类树" : key;
const classificationChildLabel = (key: "project_category") =>
  key === "project_category" ? "项目小类" : key;
const classificationNodes = computed(
  () => classificationCatalog.value.project_category,
);
/* 项目大类 / 小类的内置兜底名称，分类树未加载时仍能正确展示 */
const PROJECT_CATEGORY_FALLBACK_LABELS: Record<string, string> = {
  BUSINESS_PROJECT: "经营项目",
  RND_PROJECT: "研发项目",
};
const PROJECT_WORK_TYPE_CATEGORY: Record<string, string> = {
  RND_PROJECT_WORK: "RND_PROJECT",
  TECH_SERVICE_WORK: "BUSINESS_PROJECT",
};
const NEW_WORK_TYPE_ORDER = [
  "RND_PROJECT_WORK",
  "TECH_SERVICE_WORK",
  "DEMO_PROMOTION_WORK",
  "MARKETING_WORK",
  "MANAGEMENT_WORK",
  "OTHER_WORK",
];
const LEGACY_WORK_TYPES = ["PROJECT", "MANAGEMENT", "OTHER", "TECH_SERVICE", "OBSERVE_PROMOTE"];
const reusableWorkType = (value: string, projectType = "") =>
  ({
    PROJECT: projectType === "BUSINESS_PROJECT" ? "TECH_SERVICE_WORK" : "RND_PROJECT_WORK",
    MANAGEMENT: "MANAGEMENT_WORK",
    OTHER: "OTHER_WORK",
    TECH_SERVICE: "TECH_SERVICE_WORK",
    OBSERVE_PROMOTE: "DEMO_PROMOTION_WORK",
  })[value] || value;
const isProjectWorkType = (value: string) =>
  value === "PROJECT" || Object.prototype.hasOwnProperty.call(PROJECT_WORK_TYPE_CATEGORY, value);
const requiredProjectCategoryForWorkType = (value: string) =>
  PROJECT_WORK_TYPE_CATEGORY[value] || "";
const workTypeOptionsForEditor = computed(() => {
  const rows = activeConfigOptions("work_type").filter(
    (item) => !LEGACY_WORK_TYPES.includes(item.value) || item.value === form.work_type,
  );
  const sorted = rows.sort((left, right) => {
    const leftIndex = NEW_WORK_TYPE_ORDER.indexOf(left.value);
    const rightIndex = NEW_WORK_TYPE_ORDER.indexOf(right.value);
    return (leftIndex < 0 ? 99 : leftIndex) - (rightIndex < 0 ? 99 : rightIndex);
  });
  const seenLabels = new Set<string>();
  return sorted.filter((item) => {
    const key = item.label.trim();
    if (item.value === form.work_type) {
      seenLabels.add(key);
      return true;
    }
    if (seenLabels.has(key)) return false;
    seenLabels.add(key);
    return true;
  });
});
const reportWorkTypeOptions = computed(() => {
  const seenLabels = new Set<string>();
  return activeConfigOptions("work_type")
    .filter((item) => !LEGACY_WORK_TYPES.includes(item.value))
    .sort((left, right) => {
      const leftIndex = NEW_WORK_TYPE_ORDER.indexOf(left.value);
      const rightIndex = NEW_WORK_TYPE_ORDER.indexOf(right.value);
      return (leftIndex < 0 ? 99 : leftIndex) - (rightIndex < 0 ? 99 : rightIndex);
    })
    .filter((item) => {
      const key = item.label.trim();
      if (seenLabels.has(key)) return false;
      seenLabels.add(key);
      return true;
    });
});
const reportProjectOptions = computed(() =>
  projects.value
    .filter((item) => item.status !== "DELETED")
    .slice()
    .sort((left, right) => left.name.localeCompare(right.name, "zh-CN")),
);
const reportStatusOptions = [
  { value: "DRAFT", label: "草稿" },
  { value: "PENDING_APPROVAL", label: "审批中" },
  { value: "APPROVED", label: "已通过" },
  { value: "REJECTED", label: "已驳回" },
  { value: "LOCKED", label: "已锁定" },
];
const projectCategoryOptions = computed(() =>
  classificationCatalog.value.project_category.filter(
    (item) => item.is_active,
  ),
);
const projectCategoryLabelOf = (value: string | null | undefined) => {
  if (!value) return "—";
  const node = classificationCatalog.value.project_category.find(
    (item) => item.value === value,
  );
  return node?.label || PROJECT_CATEGORY_FALLBACK_LABELS[value] || value;
};
const projectSubCategoryLabelOf = (value: string | null | undefined) => {
  if (!value) return "—";
  for (const major of classificationCatalog.value.project_category) {
    const child = major.children.find((item) => item.value === value);
    if (child) return child.label;
  }
  return value;
};
/* 项目小类按所选项目大类联动 */
const projectSubCategoryOptions = (major: string) => {
  const node = classificationCatalog.value.project_category.find(
    (item) => item.value === major,
  );
  return (node?.children || []).filter((child) => child.is_active);
};
const openClassificationForm = (
  tree: "project_category",
  parent: ClassificationNode | null,
) => {
  classificationEditingId.value = null;
  Object.assign(classificationForm, {
    tree,
    parent_id: parent ? parent.id : null,
    value: "",
    label: "",
    sort_order:
      ((parent
        ? parent.children.length
        : classificationCatalog.value[tree].length) +
        1) *
      10,
    is_active: true,
  });
  classificationFormOpen.value = true;
};
const editClassificationNode = (
  tree: "project_category",
  node: ClassificationNode,
) => {
  classificationEditingId.value = node.id;
  Object.assign(classificationForm, {
    tree,
    parent_id: node.parent_id,
    value: node.value,
    label: node.label,
    sort_order: node.sort_order,
    is_active: node.is_active,
  });
  classificationFormOpen.value = true;
};
const classificationFormCategory = computed(() =>
  classificationForm.parent_id ? "project_sub_category" : classificationForm.tree,
);
const saveClassificationNode = async () => {
  const label = classificationForm.label.trim();
  const value = classificationForm.value.trim();
  if (!label || (!classificationEditingId.value && !value)) {
    errorMessage.value = "请填写分类编码和显示名称";
    return;
  }
  try {
    if (classificationEditingId.value) {
      await api<ConfigOption>(
        `/api/v1/admin/config/options/${classificationEditingId.value}`,
        {
          method: "PATCH",
          body: JSON.stringify({
            label,
            parent_id: classificationForm.parent_id,
            sort_order: Number(classificationForm.sort_order) || 0,
            is_active: classificationForm.is_active,
          }),
        },
      );
      successMessage.value = "分类项已更新";
    } else {
      await api<ConfigOption>("/api/v1/admin/config/options", {
        method: "POST",
        body: JSON.stringify({
          category: classificationFormCategory.value,
          value,
          label,
          parent_id: classificationForm.parent_id,
          sort_order: Number(classificationForm.sort_order) || 0,
          is_active: classificationForm.is_active,
        }),
      });
      successMessage.value = "分类项已保存";
    }
    classificationFormOpen.value = false;
    classificationEditingId.value = null;
    await refreshAdminConfiguration();
  } catch (error) {
    errorMessage.value = configOptionErrorMessage(error);
  }
};
const toggleClassificationNode = async (node: ClassificationNode) => {
  try {
    await api<ConfigOption>(`/api/v1/admin/config/options/${node.id}`, {
      method: "PATCH",
      body: JSON.stringify({
        label: node.label,
        parent_id: node.parent_id,
        sort_order: node.sort_order,
        is_active: !node.is_active,
      }),
    });
    successMessage.value = node.is_active ? "分类项已停用" : "分类项已启用";
    await refreshAdminConfiguration();
  } catch (error) {
    errorMessage.value = configOptionErrorMessage(error);
  }
};
const deleteClassificationNode = async (node: ClassificationNode) => {
  if (!window.confirm(`确定删除分类“${node.label}”吗？`)) return;
  try {
    await api(`/api/v1/admin/config/options/${node.id}`, { method: "DELETE" });
    successMessage.value = "分类项已删除";
    await refreshAdminConfiguration();
  } catch (error) {
    errorMessage.value = configOptionErrorMessage(error);
  }
};
const activeConfigOptions = (category: string) =>
  configOptions.value[category] || [];
const visibleConfigOptions = computed(
  () => adminConfigOptions.value[configurationCategory.value] || [],
);
const budgetCategoryLabel = (category: "BUSINESS_PROJECT" | "RND_PROJECT") =>
  category === "RND_PROJECT" ? "研发项目" : "经营项目";
const configOptionErrorMessage = (error: unknown) =>
  (
    ({
      CONFIG_OPTION_EXISTS: "该分类下的选项值已经存在",
      CONFIG_OPTION_IN_USE: "该选项已被业务数据使用，不能停用或删除",
      BUILTIN_CONFIG_OPTION_DISABLE_ONLY: "系统默认选项不能删除，只能停用",
      INVALID_CONFIG_CATEGORY: "配置分类无效",
    }) as Record<string, string>
  )[error instanceof Error ? error.message : ""] || "配置项保存失败";
const resetConfigurationForm = () => {
  configurationFormOpen.value = false;
  configurationEditingId.value = null;
  Object.assign(configurationForm, {
    category: configurationCategory.value,
    value: "",
    label: "",
    sort_order:
      (adminConfigOptions.value[configurationCategory.value]?.length || 0) + 1,
    is_active: true,
  });
};
const openConfigurationForm = () => {
  resetConfigurationForm();
  configurationForm.category = configurationCategory.value;
  configurationFormOpen.value = true;
};
const editConfigurationOption = (option: ConfigOption) => {
  configurationEditingId.value = option.id;
  Object.assign(configurationForm, {
    category: option.category,
    value: option.value,
    label: option.label,
    sort_order: option.sort_order,
    is_active: option.is_active,
  });
  configurationFormOpen.value = true;
};
const saveConfigurationOption = async () => {
  const label = configurationForm.label.trim();
  const value = configurationForm.value.trim();
  if (!label || (!configurationEditingId.value && !value)) {
    errorMessage.value = "请填写选项值和显示名称";
    return;
  }
  try {
    const wasEditing = Boolean(configurationEditingId.value);
    if (configurationEditingId.value)
      await api<ConfigOption>(
        `/api/v1/admin/config/options/${configurationEditingId.value}`,
        {
          method: "PATCH",
          body: JSON.stringify({
            label,
            sort_order: Number(configurationForm.sort_order) || 0,
            is_active: configurationForm.is_active,
          }),
        },
      );
    else
      await api<ConfigOption>("/api/v1/admin/config/options", {
        method: "POST",
        body: JSON.stringify({
          category: configurationForm.category,
          value,
          label,
          sort_order: Number(configurationForm.sort_order) || 0,
          is_active: configurationForm.is_active,
        }),
      });
    resetConfigurationForm();
    await Promise.all([refreshAdminConfiguration(), refresh()]);
    successMessage.value = wasEditing ? "配置项已更新" : "配置项已创建";
  } catch (error) {
    errorMessage.value = configOptionErrorMessage(error);
  }
};
const deleteConfigurationOption = async (option: ConfigOption) => {
  if (option.is_builtin || !window.confirm(`确定删除“${option.label}”吗？`))
    return;
  try {
    await api(`/api/v1/admin/config/options/${option.id}`, {
      method: "DELETE",
    });
    await refreshAdminConfiguration();
    await refresh();
    successMessage.value = "配置项已删除";
  } catch (error) {
    errorMessage.value = configOptionErrorMessage(error);
  }
};
const workCalendarStats = computed(() => ({
  workday: adminWorkCalendarItems.value.filter((item) => item.day_type === "WORKDAY").length,
  holiday: adminWorkCalendarItems.value.filter((item) => item.day_type === "HOLIDAY").length,
}));
const sortedWorkCalendarItems = computed(() =>
  [...adminWorkCalendarItems.value].sort((a, b) => a.calendar_date.localeCompare(b.calendar_date)),
);
const workCalendarTypeLabel = (type: string) =>
  type === "WORKDAY" ? "调休工作日" : "法定假日";
const openWorkCalendarForm = (item?: WorkCalendarDay) => {
  Object.assign(workCalendarForm, {
    calendar_date: item?.calendar_date || `${workCalendarYear.value}-01-01`,
    day_type: item?.day_type || "HOLIDAY",
    name: item?.name || "",
    source: item?.source || "",
  });
  workCalendarFormOpen.value = true;
};
const saveWorkCalendarDay = async () => {
  if (!workCalendarForm.calendar_date || !workCalendarForm.name.trim()) {
    errorMessage.value = "请填写日期和名称";
    return;
  }
  try {
    await api<WorkCalendarDay>(
      `/api/v1/admin/work-calendar/${workCalendarForm.calendar_date}`,
      {
        method: "PUT",
        body: JSON.stringify({
          day_type: workCalendarForm.day_type,
          name: workCalendarForm.name.trim(),
          source: workCalendarForm.source.trim() || null,
        }),
      },
    );
    workCalendarYear.value = Number(workCalendarForm.calendar_date.slice(0, 4)) || workCalendarYear.value;
    workCalendarFormOpen.value = false;
    await Promise.all([refreshAdminConfiguration(), refresh()]);
    successMessage.value = "工作日历已保存";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "工作日历保存失败";
  }
};
const deleteWorkCalendarDay = async (item: WorkCalendarDay) => {
  if (item.is_builtin) {
    errorMessage.value = "内置官方日期不能删除，可以编辑类型或名称";
    return;
  }
  if (!window.confirm(`确定删除 ${item.calendar_date} 的覆盖项吗？删除后将回到默认周末规则。`)) return;
  try {
    await api(`/api/v1/admin/work-calendar/${item.calendar_date}`, { method: "DELETE" });
    await Promise.all([refreshAdminConfiguration(), refresh()]);
    successMessage.value = "工作日历覆盖项已删除";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "工作日历删除失败";
  }
};
const adminPermissionAvailableUsers = computed(() =>
  demoUsers.value.filter(
    (person) =>
      !adminPermissions.value.some((item) => item.user_id === person.id),
  ),
);
const resetAdminPermissionForm = () => {
  adminPermissionFormOpen.value = false;
  Object.assign(adminPermissionForm, {
    user_id: adminPermissionAvailableUsers.value[0]?.id || 0,
    can_manage_projects: false,
    can_manage_contracts: false,
    can_manage_receipts: false,
    can_manage_payments: false,
    can_view_project_board: false,
    can_manage_counterparties: false,
    can_approve_cash: false,
    can_manage_worklogs: false,
    can_manage_integrations: false,
    can_manage_admins: false,
    can_manage_configuration: false,
    project_data_scope: "OWNED",
    scope_department_id: null,
    is_active: true,
  });
};
const openAdminPermissionForm = () => {
  resetAdminPermissionForm();
  adminPermissionFormOpen.value = true;
};
const saveNewAdminPermission = async () => {
  if (!adminPermissionForm.user_id) {
    errorMessage.value = "请选择要加入的组织人员";
    return;
  }
  if (
    !permissionLabels.some(
      (permission) => adminPermissionForm[permission.field],
    )
  ) {
    errorMessage.value = "至少选择一个可见管理菜单";
    return;
  }
  if (
    adminPermissionForm.project_data_scope === "DEPARTMENT" &&
    !adminPermissionForm.scope_department_id
  ) {
    errorMessage.value = "请选择项目数据权限对应的部门";
    return;
  }
  try {
    await api<AdminPermission>(
      `/api/v1/admin/permissions/${adminPermissionForm.user_id}`,
      { method: "PATCH", body: JSON.stringify(adminPermissionForm) },
    );
    const selected = demoUsers.value.find(
      (person) => person.id === adminPermissionForm.user_id,
    );
    resetAdminPermissionForm();
    await refreshAdminPermissions();
    successMessage.value = `${selected?.name || "管理员"} 已加入管理权限`;
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "管理员权限保存失败";
  }
};
const queryAdminPermissions = async () => {
  try {
    await refreshAdminPermissions();
    errorMessage.value = "";
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "管理员列表查询失败";
  }
};
const saveAdminPermission = async (item: AdminPermission) => {
  if (item.is_system_admin) return;
  if (item.project_data_scope === "DEPARTMENT" && !item.scope_department_id) {
    errorMessage.value = "请选择项目数据权限对应的部门";
    return;
  }
  adminPermissionSavingId.value = item.user_id;
  try {
    const payload = {
      can_manage_projects: item.can_manage_projects,
      can_manage_contracts: item.can_manage_contracts,
      can_manage_receipts: item.can_manage_receipts,
      can_manage_payments: item.can_manage_payments,
      can_view_project_board: item.can_view_project_board,
      can_manage_counterparties: item.can_manage_counterparties,
      can_approve_cash: item.can_approve_cash,
      can_manage_worklogs: item.can_manage_worklogs,
      can_manage_integrations: item.can_manage_integrations,
      can_manage_admins: item.can_manage_admins,
      can_manage_configuration: item.can_manage_configuration,
      project_data_scope: item.project_data_scope,
      scope_department_id:
        item.project_data_scope === "DEPARTMENT"
          ? item.scope_department_id
          : null,
      is_active: item.is_active,
    };
    const result = await api<AdminPermission>(
      `/api/v1/admin/permissions/${item.user_id}`,
      { method: "PATCH", body: JSON.stringify(payload) },
    );
    Object.assign(item, result);
    await refreshAdminPermissions();
    successMessage.value = `${item.user_name} 的管理权限已保存`;
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "管理员权限保存失败";
  } finally {
    adminPermissionSavingId.value = null;
  }
};
const clearAdminPermission = async (item: AdminPermission) => {
  if (
    item.is_system_admin ||
    !window.confirm(`确定清除 ${item.user_name} 的全部管理权限吗？`)
  )
    return;
  adminPermissionSavingId.value = item.user_id;
  try {
    await api(`/api/v1/admin/permissions/${item.user_id}`, {
      method: "DELETE",
    });
    item.can_manage_projects = false;
    item.can_manage_worklogs = false;
    item.can_manage_integrations = false;
    item.can_manage_admins = false;
    item.is_active = false;
    await refreshAdminPermissions();
    successMessage.value = `${item.user_name} 的管理权限已清除`;
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "管理员权限清除失败";
  } finally {
    adminPermissionSavingId.value = null;
  }
};
const validateWorklogDateRange = (startDate: string, endDate: string) => {
  if (!startDate || !endDate) return "请选择开始日期和结束日期";
  if (startDate > endDate) return "工时开始日期不能晚于结束日期";
  if (startDate.slice(0, 7) !== endDate.slice(0, 7))
    return "工时开始日期和结束日期不能跨月";
  return "";
};
const worklogErrorMessage = (error: unknown, fallback: string) => {
  const raw = error instanceof Error ? error.message : "";
  return (
    (
      {
        DATE_RANGE_INVALID: "工时开始日期不能晚于结束日期",
        DATE_RANGE_CROSSES_MONTH: "工时开始日期和结束日期不能跨月",
        WORKLOG_QUANTITY_MISMATCH:
          "工时天数必须等于开始日期至结束日期的工作日天数",
        WORKLOG_NO_WORKDAY: "所选日期范围内没有工作日，请重新选择日期",
        WORKLOG_DATE_OVERLAP:
          "该人员已有日期重叠的工时，请调整开始日期或结束日期",
      } as Record<string, string>
    )[raw] ||
    raw ||
    fallback
  );
};
const resetAdminWorklogForm = () => {
  adminEditingId.value = null;
  adminWorklogFormOpen.value = false;
  Object.assign(adminForm, {
    project_id: 0,
    project_type:
      projectCategoryOptions.value[0]?.value || "RND_PROJECT",
    stage: activeConfigOptions("project_stage")[0]?.value || "开发",
    work_type: workTypeOptionsForEditor.value[0]?.value || "RND_PROJECT_WORK",
    work_status: activeConfigOptions("work_status")[0]?.value || "LOCAL",
    fill_date: "",
    start_date: "",
    end_date: "",
    quantity: 1,
    unit: "DAY",
    description: "",
  });
};
const openAdminWorklogEditor = (item: AdminWorklog) => {
  adminEditingId.value = item.id;
  Object.assign(adminForm, {
    project_id: item.project_id,
    project_type:
      projects.value.find((project) => project.id === item.project_id)
        ?.project_type ||
      projectCategoryOptions.value[0]?.value ||
      "RND_PROJECT",
    stage: item.stage,
    work_type: item.work_type,
    work_status: item.work_status,
    fill_date: item.fill_date || item.start_date,
    start_date: item.start_date,
    end_date: item.end_date,
    quantity: Number(item.quantity),
    unit: "DAY",
    description: item.description,
  });
  adminWorklogFormOpen.value = true;
};
const saveAdminWorklog = async () => {
  if (!adminEditingId.value) return;
  const dateError = validateWorklogDateRange(
    adminForm.start_date,
    adminForm.end_date,
  );
  if (dateError) {
    errorMessage.value = dateError;
    return;
  }
  try {
    const payload = { ...adminForm, fill_date: adminForm.fill_date || adminForm.start_date };
    await api<AdminWorklog>(`/api/v1/admin/worklogs/${adminEditingId.value}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
    resetAdminWorklogForm();
    await refreshAdminWorklogs();
    successMessage.value = "工时已更新，审批状态保持不变";
  } catch (error) {
    errorMessage.value = worklogErrorMessage(error, "工时修改失败");
  }
};
const deleteAdminWorklog = async (item: AdminWorklog) => {
  if (
    !window.confirm(
      `确定删除 ${item.user_name_snapshot} 的这条工时吗？删除后不可恢复。`,
    )
  )
    return;
  try {
    await api(`/api/v1/admin/worklogs/${item.id}`, { method: "DELETE" });
    await refreshAdminWorklogs();
    successMessage.value = "工时已删除，关联审批任务已同步清理";
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "工时删除失败";
  }
};
const filteredWorklogs = computed(() =>
  selectedStatus.value
    ? worklogs.value.filter((item) => item.status === selectedStatus.value)
    : worklogs.value,
);
const canWithdrawWorklog = (item: Worklog | null | undefined) =>
  item?.status === "PENDING_APPROVAL";
const canWithdrawSelectedWorklog = computed(
  () =>
    canWithdrawWorklog(selectedTask.value?.worklog) ||
    selectedTask.value?.status === "PENDING",
);
const approvalItems = computed(() =>
  approvalTab.value === "pending"
    ? pendingApprovals.value
    : processedApprovals.value,
);
const selectedApprovalTasks = computed(() =>
  pendingApprovals.value.filter((task) => selectedApprovalIds.value.includes(task.id)),
);
const allPendingApprovalSelected = computed(
  () =>
    pendingApprovals.value.length > 0 &&
    pendingApprovals.value.every((task) => selectedApprovalIds.value.includes(task.id)),
);
watch(approvalTab, () => {
  selectedApprovalIds.value = [];
});
watch(pendingApprovals, (items) => {
  selectedApprovalIds.value = selectedApprovalIds.value.filter((id) =>
    items.some((task) => task.id === id),
  );
});
watch(worklogCalendarMonth, () => {
  if (!authRequired.value) void refreshWorklogCalendar();
});
const calendarWeekdays = ["一", "二", "三", "四", "五", "六", "日"];
const worklogCalendarTitle = computed(() => {
  const [year, month] = worklogCalendarMonth.value.split("-");
  return `${year}年${Number(month || 1)}月`;
});
const worklogCalendarWeeks = computed(() => {
  const days = worklogCalendar.value?.days || [];
  if (!days.length) return [] as Array<Array<WorklogCalendarDay | null>>;
  const cells: Array<WorklogCalendarDay | null> = [];
  const firstDate = new Date(`${days[0].date}T00:00:00Z`);
  const leading = (firstDate.getUTCDay() + 6) % 7;
  for (let index = 0; index < leading; index += 1) cells.push(null);
  cells.push(...days);
  while (cells.length % 7 !== 0) cells.push(null);
  const weeks: Array<Array<WorklogCalendarDay | null>> = [];
  for (let index = 0; index < cells.length; index += 7) {
    weeks.push(cells.slice(index, index + 7));
  }
  return weeks;
});
const fillableProjects = computed(() =>
  projects.value.filter((item) =>
    worklogProjectOptions.value.some((option) => option.project_id === item.id),
  ),
);
const filteredProjects = computed(() => {
  const query = projectQuery.value.trim().toLowerCase();
  if (!query) return fillableProjects.value;
  return fillableProjects.value.filter(
    (item) =>
      item.id === Number(form.project_id) ||
      item.name.toLowerCase().includes(query) ||
      item.code.toLowerCase().includes(query),
  );
});
const adminFilteredProjects = computed(() =>
  projects.value.filter(
    (project) =>
      project.status !== "DELETED" &&
      (!adminForm.project_type ||
        project.project_type === adminForm.project_type),
  ),
);
const projectDepartmentOptions = computed(() =>
  departments.value
    .filter((item) => item.is_active)
    .sort((left, right) =>
      (left.path || left.name).localeCompare(right.path || right.name, "zh-CN"),
    ),
);
const projectOwnerOptions = computed(() =>
  demoUsers.value
    .filter((person) =>
      projects.value.some((project) => project.owner_user_id === person.id),
    )
    .sort((left, right) => left.name.localeCompare(right.name, "zh-CN")),
);
const projectDepartmentTree = computed<OrgDepartmentNode[]>(() => {
  const options = projectDepartmentOptions.value;
  const ids = new Set(options.map((item) => item.id));
  const children = new Map<number | null, OrgDepartment[]>();
  options.forEach((item) => {
    const parentId =
      item.parent_id && ids.has(item.parent_id) ? item.parent_id : null;
    const items = children.get(parentId) || [];
    items.push(item);
    children.set(parentId, items);
  });
  const rows: OrgDepartmentNode[] = [];
  const walk = (parentId: number | null, depth: number) => {
    const items = (children.get(parentId) || [])
      .slice()
      .sort((left, right) => left.name.localeCompare(right.name, "zh-CN"));
    items.forEach((item) => {
      const hasChildren = (children.get(item.id) || []).length > 0;
      rows.push({ department: item, depth, hasChildren });
      if (hasChildren && projectDepartmentExpanded.value.has(item.id))
        walk(item.id, depth + 1);
    });
  };
  walk(null, 0);
  return rows;
});
const selectedProjectDepartmentLabel = computed(() => {
  if (!projectFilterDepartment.value) return "全部部门";
  const department = projectDepartmentOptions.value.find(
    (item) => item.id === projectFilterDepartment.value,
  );
  return department?.path || department?.name || "全部部门";
});
const projectDepartmentScope = (departmentId: number | null) => {
  if (!projectFilterDepartment.value) return true;
  if (!departmentId) return false;
  const scope = new Set<number>([projectFilterDepartment.value]);
  let changed = true;
  while (changed) {
    changed = false;
    for (const department of departments.value) {
      if (
        department.parent_id &&
        scope.has(department.parent_id) &&
        !scope.has(department.id)
      ) {
        scope.add(department.id);
        changed = true;
      }
    }
  }
  return scope.has(departmentId);
};
const projectManagementFilteredProjects = computed(() => {
  return managedProjects.value;
});
const projectPageCount = computed(() =>
  Math.max(1, Math.ceil(projectListTotal.value / projectPageSize.value)),
);
const projectManagementPagedProjects = computed(() => managedProjects.value);
const projectListUrl = () => {
  const params = new URLSearchParams({
    page: String(projectPage.value),
    page_size: String(projectPageSize.value),
    data_scope: projectDataScope.value,
  });
  if (projectFilterType.value)
    params.set("project_type", projectFilterType.value);
  if (projectFilterSubCategory.value)
    params.set("project_sub_category", projectFilterSubCategory.value);
  if (projectFilterStatus.value)
    params.set("status", projectFilterStatus.value);
  if (projectFilterDepartment.value)
    params.set("department_id", String(projectFilterDepartment.value));
  if (projectFilterOwner.value)
    params.set("owner_user_id", String(projectFilterOwner.value));
  if (projectFilterCustomer.value)
    params.set("customer_id", String(projectFilterCustomer.value));
  if (projectFilterKeyword.value.trim())
    params.set("keyword", projectFilterKeyword.value.trim());
  return `/api/v1/projects/page?${params.toString()}`;
};
const refreshProjectPage = async () => {
  projectListLoading.value = true;
  try {
    const result = await api<ProjectList>(projectListUrl());
    managedProjects.value = result.items;
    projectListTotal.value = result.total;
    if (projectPage.value > result.page_count)
      projectPage.value = result.page_count;
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "项目列表加载失败";
  } finally {
    projectListLoading.value = false;
  }
};
const queryProjects = () => {
  projectPage.value = 1;
  void refreshProjectPage();
};
watch(
  [
    projectFilterType,
    projectFilterSubCategory,
    projectFilterStatus,
    projectFilterDepartment,
    projectFilterOwner,
    projectFilterCustomer,
    projectFilterKeyword,
    projectDataScope,
  ],
  () => {
    projectPage.value = 1;
  },
);
watch(projectPageCount, (pageCount) => {
  if (projectPage.value > pageCount) projectPage.value = pageCount;
});
const changeProjectPage = (nextPage: number) => {
  if (
    nextPage < 1 ||
    nextPage > projectPageCount.value ||
    nextPage === projectPage.value
  )
    return;
  projectPage.value = nextPage;
  void refreshProjectPage();
};
const changeProjectPageSizeMode = () => {
  if (projectPageSizeMode.value !== "custom")
    projectPageSize.value = Number(projectPageSizeMode.value);
  projectPageSize.value = Math.min(
    200,
    Math.max(1, Number(projectPageSize.value) || 20),
  );
  projectPage.value = 1;
  void refreshProjectPage();
};
const changeProjectCustomPageSize = () => {
  projectPageSize.value = Math.min(
    200,
    Math.max(1, Number(projectPageSize.value) || 20),
  );
  projectPage.value = 1;
  void refreshProjectPage();
};
const toggleProjectDepartmentPicker = () => {
  projectDepartmentPickerOpen.value = !projectDepartmentPickerOpen.value;
  if (
    projectDepartmentPickerOpen.value &&
    !projectDepartmentExpanded.value.size
  ) {
    const rootIds = projectDepartmentOptions.value
      .filter(
        (item) =>
          !item.parent_id ||
          !projectDepartmentOptions.value.some(
            (parent) => parent.id === item.parent_id,
          ),
      )
      .map((item) => item.id);
    projectDepartmentExpanded.value = new Set(rootIds);
  }
};
const toggleProjectDepartmentNode = (departmentId: number) => {
  const next = new Set(projectDepartmentExpanded.value);
  if (next.has(departmentId)) next.delete(departmentId);
  else next.add(departmentId);
  projectDepartmentExpanded.value = next;
};
const selectProjectDepartment = (departmentId: number) => {
  projectFilterDepartment.value = departmentId;
  projectDepartmentPickerOpen.value = false;
};
const resetProjectFilters = () => {
  projectFilterType.value = "";
  projectFilterSubCategory.value = "";
  projectFilterStatus.value = "";
  projectFilterDepartment.value = 0;
  projectFilterOwner.value = 0;
  projectFilterCustomer.value = 0;
  projectFilterKeyword.value = "";
  projectDepartmentPickerOpen.value = false;
  projectPage.value = 1;
  void refreshProjectPage();
};
const draftCount = computed(
  () =>
    worklogs.value.filter((item) => ["DRAFT", "REJECTED"].includes(item.status))
      .length,
);
const approvedSummary = computed(
  () => {
    const currentMonth = applicationDate().slice(0, 7);
    const count = worklogs.value.filter(
      (item) =>
        item.start_date.slice(0, 7) === currentMonth &&
        ["APPROVED", "LOCKED"].includes(item.status),
    ).length;
    return `${count} 笔`;
  },
);
const unitLabel = (_unit: string) => "天";
const formatProjectDays = (value: number | null | undefined) =>
  Number(value || 0).toFixed(1);
const projectRemainingDays = (project: Project) =>
  Number(project.budget_days || 0) - Number(project.actual_days || 0);
const projectExecutionLabel = (status: string) =>
  ({
    NOT_STARTED: "未开始",
    IN_PROGRESS: "正常执行",
    NEAR_BUDGET: "接近预算",
    OVER_BUDGET: "已超预算",
  })[status] || status;
const projectExecutionClass = (status: string) =>
  ({
    NOT_STARTED: "neutral",
    IN_PROGRESS: "teal",
    NEAR_BUDGET: "warning",
    OVER_BUDGET: "danger",
  })[status] || "neutral";
const isSystemAdmin = computed(
  () => user.value.roles?.includes("SYSTEM_ADMIN") === true,
);
const canManage = (permission: ManagementPermission) =>
  isSystemAdmin.value ||
  user.value.management_permissions?.includes(permission) === true;
const canAction = (resource: string, action: string) =>
  isSystemAdmin.value ||
  user.value.permission_menus?.some(
    (menu) => menu.menu_code === resource && menu.actions.includes(action),
  ) === true;
const canManageAny = computed(
  () =>
    isSystemAdmin.value || (user.value.management_permissions?.length || 0) > 0,
);
const managementHome = computed<Page>(() => {
  if (canManage("projects")) return "projects";
  if (canManage("contracts")) return "projectContracts";
  if (canManage("receipts")) return "projectReceipts";
  if (canManage("payments")) return "projectPayments";
  if (canManage("receipt_ledger")) return "receiptLedger";
  if (canManage("payment_plan")) return "paymentPlans";
  if (canManage("business_analysis")) return "businessAnalysis";
  if (canManage("project_expenses")) return "projectExpenses";
  if (canManage("cost_review")) return "costReview";
  if (canManage("project_board")) return "projectBoard";
  if (canManage("counterparties")) return "customers";
  if (canManage("worklogs")) return "monthlyWorklogLedger";
  if (canManage("integrations")) return "integrations";
  if (canManage("configuration")) return "configuration";
  return "adminPermissions";
});
const mobileManagementItems = computed(() =>
  [
    { page: "monthlyWorklogLedger", permission: "worklogs" as ManagementPermission, label: "工时月度台账", icon: "ledger" },
    { page: "adminWorklogs", permission: "worklogs" as ManagementPermission, label: "工时明细台账", icon: "ledger" },
    { page: "projects", permission: "projects" as ManagementPermission, label: "项目管理", icon: "projects" },
    { page: "projectContracts", permission: "contracts" as ManagementPermission, label: "项目合同", icon: "contract" },
    { page: "projectReceipts", permission: "receipts" as ManagementPermission, label: "合同收款", icon: "receipt" },
    { page: "projectPayments", permission: "payments" as ManagementPermission, label: "合同付款", icon: "payment" },
    { page: "receiptLedger", permission: "receipt_ledger" as ManagementPermission, label: "回款台账", icon: "receipt" },
    { page: "paymentPlans", permission: "payment_plan" as ManagementPermission, label: "付款计划", icon: "payment" },
    { page: "businessAnalysis", permission: "business_analysis" as ManagementPermission, label: "经营分析", icon: "board" },
    { page: "expenseContractAnalysis", permission: "contracts" as ManagementPermission, label: "支出合同分析", icon: "board" },
    { page: "projectExpenses", permission: "project_expenses" as ManagementPermission, label: "项目费用", icon: "cost" },
    { page: "laborCosts", permission: "labor_costs" as ManagementPermission, label: "人工成本结转", icon: "cost" },
    { page: "costReview", permission: "cost_review" as ManagementPermission, label: "费用复核", icon: "cost" },
    { page: "projectBoard", permission: "project_board" as ManagementPermission, label: "项目看板", icon: "board" },
    { page: "customers", permission: "counterparties" as ManagementPermission, label: "客户管理", icon: "customer" },
    { page: "suppliers", permission: "counterparties" as ManagementPermission, label: "供应商管理", icon: "supplier" },
    { page: "integrations", permission: "integrations" as ManagementPermission, label: "集成与通知", icon: "integration" },
    { page: "adminPermissions", permission: "admins" as ManagementPermission, label: "权限管理", icon: "admin" },
    { page: "configuration", permission: "configuration" as ManagementPermission, label: "基础配置", icon: "config" },
  ].filter((item) => canManage(item.permission)),
);
const ownedProjectRows = computed(() => workbenchOverview.value?.owned_projects || []);
const workbenchMetric = (key: string) =>
  Number(workbenchOverview.value?.metrics?.[key] || 0);
const workbenchReminderLabel = (kind: string) =>
  ({
    RECEIVABLE: "应收提醒",
    PAYABLE: "应付提醒",
    OVERDUE_RECEIVABLE: "应收逾期",
    OVERDUE_PAYABLE: "应付逾期",
  })[kind] || "提醒";
const auditActionLabel = (action: string) =>
  ({
    CREATE: "创建",
    UPDATE: "编辑",
    DELETE: "删除",
    SUBMIT: "提交",
    APPROVE: "审批通过",
    REJECT: "驳回",
    REVERSE: "冲销",
    UPDATE_APPROVAL_CHAIN: "调整审批链",
    UPDATE_DAILY_COST: "更新单天成本",
  })[action] || action;
const approvalTimelineEventLabel = (event: string) =>
  ({
    CREATE: "创建单据",
    UPDATE: "修改单据",
    DELETE: "删除单据",
    SUBMIT: "提交审批",
    WITHDRAW: "撤回申请",
    APPROVE: "审批通过",
    REJECT: "审批驳回",
    REVERSE: "冲销",
    CONFIRM_PAYMENT: "确认付款",
    AUTO_APPROVE: "系统自动通过",
  })[event] || auditActionLabel(event);
const expenseApprovalActionLabel = (action: string) =>
  ({
    SUBMIT: "提交审批",
    APPROVE: "节点通过",
    AUTO_APPROVE: "系统自动通过",
    REJECT: "审批驳回",
    CONFIRM_PAYMENT: "出纳确认支付",
    WITHDRAW: "撤回申请",
    "提交审批": "提交审批",
    "节点通过": "节点通过",
    "系统自动通过": "系统自动通过",
    "审批驳回": "审批驳回",
    "出纳确认支付": "出纳确认支付",
    "撤回申请": "撤回申请",
  })[action] || action;
const workbenchGreeting = computed(() => {
  const hour = Number(formatApplicationParts(dateTimeParts, currentTime.value).hour);
  if (hour < 6) return "晚上好";
  if (hour < 9) return "早上好";
  if (hour < 12) return "上午好";
  if (hour < 14) return "中午好";
  if (hour < 18) return "下午好";
  return "晚上好";
});
const todayLabel = computed(() =>
  currentTime.value.toLocaleDateString("zh-CN", {
    timeZone: APPLICATION_TIME_ZONE,
    year: "numeric",
    month: "long",
    day: "numeric",
    weekday: "long",
  }),
);
const pageTitle = computed(
  () =>
    ({
      workbench: "工作台",
      worklogs: "我的工时",
      editor: "我的工时",
      detail: "我的工时",
      approvals: "工时审批",
      approvalDetail: "工时审批",
      receiptDetail: "合同收款",
      paymentDetail: "合同付款",
      reports: "工时看板",
      monthlyWorklogLedger: "工时月度台账",
      adminWorklogs: "工时台账",
      projects: "项目管理",
      projectDetail: "项目详情",
      projectContracts: "项目合同",
      projectReceipts: "合同收款",
      projectPayments: "合同付款",
      receiptLedger: "回款台账",
      paymentPlans: "付款计划",
      businessAnalysis: "经营分析",
      expenseContractAnalysis: "支出合同分析",
      projectExpenses: "项目费用",
      laborCosts: "人工成本结转",
      expenseDetail: "成本单详情",
      costReview: "费用复核",
      projectBoard: "项目看板",
      suppliers: "供应商管理",
      customers: "客户管理",
      integrations: "集成与通知",
      adminPermissions: "权限管理",
      approvalPositions: "审批岗位",
      configuration: "基础配置",
    })[page.value],
);
const reportTotalSummary = computed(() => {
  if (!report.value) return "0 天";
  return `${report.value.metrics.total_days || 0} 天`;
});
const reportBudgetSummary = computed(
  () => `${formatProjectDays(report.value?.metrics.budget_days)} 天`,
);
const reportBudgetCostSummary = computed(
  () =>
    `¥${Number(report.value?.metrics.budget_cost || 0).toLocaleString("zh-CN", { minimumFractionDigits: 2 })}`,
);
const reportCostUsageSummary = computed(
  () => `${Number(report.value?.metrics.cost_usage_rate || 0).toFixed(1)}%`,
);
const reportCostSummary = computed(
  () =>
    `¥${Number(report.value?.metrics.actual_cost || 0).toLocaleString("zh-CN", { minimumFractionDigits: 2 })}`,
);
const reportBudgetUsageSummary = computed(
  () => `${Number(report.value?.metrics.budget_usage_rate || 0).toFixed(1)}%`,
);
const statusLabel = (status: string) =>
  ({
    DRAFT: "草稿",
    PRE_APPROVAL: "预立项",
    PRE_APPROVAL_FAILED: "预立项失败",
    PENDING: "审批中",
    PENDING_REVIEW: "待复核",
    PENDING_APPROVAL: "审批中",
    APPROVING: "审批中",
    APPROVED: "已通过",
    APPROVED_PENDING_PAYMENT: "待支付",
    PAID: "已支付",
    REJECTED: "已驳回",
    REVERSED: "已冲销",
    WITHDRAWN: "已撤回",
    LOCKED: "已锁定",
  })[status] || status;
const statusClass = (status: string) =>
  ({
    DRAFT: "neutral",
    PRE_APPROVAL: "info",
    PRE_APPROVAL_FAILED: "danger",
    PENDING: "warning",
    PENDING_REVIEW: "warning",
    PENDING_APPROVAL: "warning",
    APPROVING: "warning",
    APPROVED: "success",
    APPROVED_PENDING_PAYMENT: "info",
    PAID: "success",
    REJECTED: "danger",
    REVERSED: "danger",
    WITHDRAWN: "neutral",
    LOCKED: "success",
  })[status] || "neutral";
const userName = (id: number | null) =>
  demoUsers.value.find((item) => item.id === id)?.name || "未知用户";
const selectedProject = computed(
  () =>
    projects.value.find((item) => item.id === Number(form.project_id)) || null,
);
const selectedWorklogProjectOption = computed(
  () =>
    worklogProjectOptions.value.find(
      (item) => item.project_id === Number(form.project_id),
    ) || null,
);
const worklogOptionFor = (projectId: number) =>
  worklogProjectOptions.value.find((item) => item.project_id === projectId) || null;
const worklogExpectedRemaining = computed(() =>
  selectedWorklogProjectOption.value
    ? Number(
        (
          selectedWorklogProjectOption.value.remaining_days - Number(form.quantity || 0)
        ).toFixed(2),
      )
    : null,
);
const worklogBudgetSubmitBlocked = computed(() => {
  if (!isProjectWorkType(form.work_type)) return false;
  const option = selectedWorklogProjectOption.value;
  return !option || option.budget_days <= 0 || Number(worklogExpectedRemaining.value) < 0;
});
const filteredProjectMembers = computed(() => {
  const keyword = projectMembersKeyword.value.trim().toLowerCase();
  return projectMembers.value.filter((member) => {
    if (!projectMembersIncludeInactive.value && member.status !== "ACTIVE") return false;
    if (!keyword) return true;
    return [member.user_name, member.email || "", member.department_name, member.department_path]
      .some((value) => value.toLowerCase().includes(keyword));
  });
});
const activeProjectMemberIds = computed(
  () => new Set(projectMembers.value.filter((member) => member.status === "ACTIVE").map((member) => member.user_id)),
);
const organizationDepartmentIds = computed(() => {
  const selectedId = organizationPickerDepartmentId.value;
  if (!selectedId) return null;
  const result = new Set<number>([selectedId]);
  let changed = true;
  while (changed) {
    changed = false;
    departments.value.forEach((department) => {
      if (department.parent_id && result.has(department.parent_id) && !result.has(department.id)) {
        result.add(department.id);
        changed = true;
      }
    });
  }
  return result;
});
const organizationPickerUsers = computed(() => {
  const keyword = organizationPickerKeyword.value.trim().toLowerCase();
  const departmentIds = organizationDepartmentIds.value;
  return demoUsers.value.filter((person) => {
    if (departmentIds && (!person.department_id || !departmentIds.has(person.department_id))) return false;
    if (!keyword) return true;
    return [person.name, person.email || "", person.department_name, person.department_path || ""]
      .some((value) => value.toLowerCase().includes(keyword));
  });
});
const optionLabel = (category: string, value: string) =>
  activeConfigOptions(category).find((option) => option.value === value)
    ?.label || value;
const workTypeLabel = (value: string) => optionLabel("work_type", value);
const workStatusLabel = (value: string) => optionLabel("work_status", value);
const contractTypeLabel = (value: string) =>
  ({ INCOME: "收入合同", EXPENSE: "支出合同" })[value] || value;
const budgetSourceLabel = (value: string) =>
  ({
    LABOR: "人工费用",
    CONTRACT_PAYMENT: "合同付款",
    PROJECT_EXPENSE: "项目费用",
    MIXED: "合同/费用通用",
  })[value] || value;
const contractStatusLabel = (value: string) =>
  ({ ACTIVE: "执行中", COMPLETED: "已完成", TERMINATED: "已终止", DRAFT: "草稿" })[value] || value;
const contractStatusClass = (value: string) =>
  ({ ACTIVE: "success", COMPLETED: "info", TERMINATED: "neutral", DRAFT: "warning" })[value] || "neutral";
const cashStatusLabel = (value: string) =>
  ({
    DRAFT: "草稿",
    PENDING: "待出纳审批",
    PENDING_REVIEW: "待复核",
    PENDING_APPROVAL: "审批中",
    APPROVED: "已确认",
    REJECTED: "已驳回",
    REVERSED: "已冲销",
  })[value] || value;
const cashStatusClass = (value: string) =>
  ({ DRAFT: "neutral", PENDING: "warning", PENDING_REVIEW: "warning", PENDING_APPROVAL: "warning", APPROVED: "success", REJECTED: "danger", REVERSED: "neutral" })[value] || "neutral";
const moneyText = (value: number | null | undefined) =>
  `¥${Number(value || 0).toLocaleString("zh-CN", { minimumFractionDigits: 2 })}`;
const taxRateOptions = [
  { label: "0%", value: 0 },
  { label: "1%", value: 0.01 },
  { label: "3%", value: 0.03 },
  { label: "6%", value: 0.06 },
  { label: "9%", value: 0.09 },
  { label: "13%", value: 0.13 },
];
type TaxFormLike = { amount: number; amount_without_tax: number; tax_rate: number; tax_amount: number };
const roundMoney = (value: number) => Math.round((Number(value || 0) + Number.EPSILON) * 100) / 100;
const syncTaxFields = (target: TaxFormLike, source: "gross" | "net" = "gross") => {
  const gross = roundMoney(Number(target.amount || 0));
  const rate = Math.max(Number(target.tax_rate || 0), 0);
  if (source === "net") {
    target.amount_without_tax = roundMoney(Number(target.amount_without_tax || 0));
  } else {
    target.amount_without_tax = rate > 0 ? roundMoney(gross / (1 + rate)) : gross;
  }
  target.tax_amount = roundMoney(Math.max(gross - Number(target.amount_without_tax || 0), 0));
};
const taxRateText = (value: number | null | undefined) => `${roundMoney(Number(value || 0) * 100)}%`;
const analysisStatusLabel = (status: string) =>
  ({
    DONE: "已完成",
    OVERDUE: "已逾期",
    UPCOMING: "即将到期",
    PARTIAL: "部分完成",
    PLANNED: "未到期",
    CANCELLED: "已取消",
  })[status] || status;
const analysisStatusClass = (status: string) =>
  ({
    DONE: "success",
    OVERDUE: "danger",
    UPCOMING: "warning",
    PARTIAL: "info",
    PLANNED: "neutral",
    CANCELLED: "neutral",
  })[status] || "neutral";
const analysisWarningClass = (level: string) =>
  ({ CRITICAL: "danger", WARNING: "warning", INFO: "info" })[level] || "info";
const analysisWarningLabel = (level: string) =>
  ({ CRITICAL: "严重", WARNING: "预警", INFO: "提示" })[level] || level;
const analysisCloseoutLabel = (status: string) =>
  ({ NORMAL: "资金计划正常", AT_RISK: "需要关注", OVERDUE: "结项已逾期", NO_DATE: "未设置结项日期" })[status] || status;
const analysisContracts = computed(() =>
  analysisSettlementTab.value === "income"
    ? projectAnalysis.value?.settlement.income_contracts || []
    : projectAnalysis.value?.settlement.expense_contracts || [],
);
const analysisTrendMax = computed(() =>
  Math.max(
    1,
    ...(projectAnalysis.value?.cost.monthly_trend || []).map(
      (item) => item.total_cost,
    ),
  ),
);
const analysisTrendHeight = (value: number) =>
  `${Math.max(4, Math.round((value / analysisTrendMax.value) * 100))}%`;
const analysisCostCompositionWidth = (value: number) => {
  const total = Number(projectAnalysis.value?.cost.total_cost || 0);
  return `${total > 0 ? Math.max(2, Math.round((value / total) * 100)) : 0}%`;
};
const isAnalysisStageExpanded = (stageId: number) =>
  expandedAnalysisStages.value.has(stageId);
const toggleAnalysisStage = (stageId: number) => {
  const next = new Set(expandedAnalysisStages.value);
  if (next.has(stageId)) next.delete(stageId);
  else next.add(stageId);
  expandedAnalysisStages.value = next;
};
const resetProjectAnalysisState = () => {
  analysisSettlementTab.value = "income";
  expandedAnalysisStages.value = new Set();
  projectAnalysis.value = null;
  projectAnalysisError.value = "";
};
const focusProjectAnalysisWarning = (
  warning: ProjectAnalysis["warnings"][number],
) => {
  if (warning.source_type === "PROJECT") {
    projectDetailTab.value = warning.warning_type.includes("BUDGET") ? "budget" : "info";
    successMessage.value = warning.warning_type.includes("BUDGET")
      ? "已定位到项目预算，请处理预算执行风险"
      : "已定位到项目基本信息，请补充或调整项目结项日期";
    return;
  }
  if (warning.source_type === "RECEIPT" && warning.source_id) {
    if (!canManage("receipts")) {
      errorMessage.value = "你没有合同收款权限";
      return;
    }
    receiptFilterProject.value = selectedManagedProject.value?.id || 0;
    void go("projectReceipts");
    return;
  }
  if (warning.source_type === "PAYMENT" && warning.source_id) {
    if (!canManage("payments")) {
      errorMessage.value = "你没有合同付款权限";
      return;
    }
    paymentFilterProject.value = selectedManagedProject.value?.id || 0;
    void go("projectPayments");
    return;
  }
  projectDetailTab.value = "finance";
  if (warning.source_type === "CONTRACT_STAGE" && warning.source_id) {
    const contract = (projectAnalysis.value?.settlement.income_contracts || [])
      .concat(projectAnalysis.value?.settlement.expense_contracts || [])
      .find((item) => item.stages.some((stage) => stage.id === warning.source_id));
    if (contract) {
      analysisSettlementTab.value = contract.contract_type === "INCOME" ? "income" : "expense";
      expandedAnalysisStages.value = new Set([warning.source_id]);
      void nextTick(() => document.getElementById(`analysis-stage-${warning.source_id}`)?.scrollIntoView({ behavior: "smooth", block: "center" }));
      successMessage.value = "已定位到合同阶段风险";
      return;
    }
  }
  successMessage.value = "已切换到合同与资金，可查看关联明细";
};
const incomeContracts = computed(() =>
  page.value === "projectReceipts"
    ? incomeContractOptions.value
    : projectContracts.value.filter((item) => item.contract_type === "INCOME"),
);
const expenseContracts = computed(() =>
  page.value === "projectPayments"
    ? expenseContractOptions.value
    : projectContracts.value.filter((item) => item.contract_type === "EXPENSE"),
);
const contractById = (id: number) =>
  projectContracts.value.find((item) => item.id === id) || null;
const stageOptionsFor = (contractId: number) =>
  projectContractStages.value.filter((item) => item.contract_id === contractId);
const visibleReceipts = computed(() =>
  receiptTab.value === "pending"
    ? receipts.value.filter((item) => item.status === "PENDING")
    : receipts.value,
);
const visiblePayments = computed(() =>
  paymentTab.value === "pending"
    ? payments.value.filter((item) => item.can_approve)
    : payments.value,
);
const receiptSelectedStage = computed(() =>
  projectContractStages.value.find((item) => item.id === receiptForm.stage_id) ||
  null,
);
const receiptStageRemaining = computed(() =>
  receiptSelectedStage.value?.remaining_amount ??
  receiptSelectedStage.value?.amount ??
  0,
);
const paymentSelectedStage = computed(() =>
  projectContractStages.value.find((item) => item.id === paymentForm.stage_id) ||
  null,
);
const paymentStageRemaining = computed(() =>
  paymentSelectedStage.value?.remaining_amount ??
  paymentSelectedStage.value?.amount ??
  0,
);
const projectDetailWorklogs = computed(() =>
  worklogs.value.filter(
    (item) => item.project_id === selectedManagedProject.value?.id,
  ),
);
const selectedProjectContracts = computed(() =>
  projectContracts.value.filter(
    (item) => item.project_id === selectedManagedProject.value?.id,
  ),
);
const selectedProjectIncomeContracts = computed(() =>
  selectedProjectContracts.value.filter((item) => item.contract_type === "INCOME"),
);
const selectedProjectExpenseContracts = computed(() =>
  selectedProjectContracts.value.filter((item) => item.contract_type === "EXPENSE"),
);
const projectAnalysisContracts = computed(() => [
  ...(projectAnalysis.value?.settlement.income_contracts || []),
  ...(projectAnalysis.value?.settlement.expense_contracts || []),
]);
const visibleCounterparties = computed(() => {
  const items = page.value === "suppliers" ? suppliers.value : customers.value;
  const keyword = counterpartyKeyword.value.trim().toLowerCase();
  return items.filter((item) => {
    const matchesKeyword = !keyword || [item.name, item.short_name, item.code, item.unified_credit_code]
      .filter(Boolean)
      .some((value) => String(value).toLowerCase().includes(keyword));
    return matchesKeyword && (!counterpartyStatus.value || item.status === counterpartyStatus.value);
  });
});
const activeCounterpartyForm = computed(() =>
  page.value === "suppliers" ? supplierForm : customerForm,
);
const notificationStatusLabel = (value: string | undefined) =>
  ({ SENT: "发送成功", FAILED: "发送失败", PENDING: "发送中" })[value || ""] ||
  "未发送";
const notificationErrorLabel = (value: string | null | undefined) => {
  if (!value) return "飞书通知未生成，请联系系统管理员检查通知配置。";
  if (value.includes("230013"))
    return "当前飞书应用未对该审批人开放，请在飞书应用后台的“可用范围”中加入该用户后重新发送。";
  if (value.includes("230006"))
    return "飞书应用机器人能力未启用，请在飞书应用后台启用机器人后重新发送。";
  if (value.includes("OPEN_ID_MISSING"))
    return "审批人没有可用的飞书身份，请先同步组织架构后重新提交。";
  return value;
};
const reportBarMax = (key: string) =>
  Math.max(
    1,
    ...(report.value?.breakdowns[key] || []).map((item) => item.quantity),
  );
const formatDateTime = (value: string | null | undefined) => {
  if (!value) return "";
  if (/^\d{4}-\d{2}-\d{2}$/.test(value)) return value;
  const parsed = parseApplicationDateTime(value);
  if (Number.isNaN(parsed.getTime())) return value;
  const parts = formatApplicationParts(dateTimeParts, parsed);
  return `${parts.year}-${parts.month}-${parts.day} ${parts.hour}:${parts.minute}`;
};
const reportTypeLabel = (value: string) =>
  ({
    PROJECT: "项目工时",
    MANAGEMENT: "管理工时",
    OTHER: "其他工时",
    RND_PROJECT_WORK: "研发项目工时",
    TECH_SERVICE_WORK: "技术服务工时",
    DEMO_PROMOTION_WORK: "观摩推广工时",
    MARKETING_WORK: "市场营销工时",
    MANAGEMENT_WORK: "管理工时",
    OTHER_WORK: "其他工时",
    TECH_SERVICE: "技术服务工时",
    OBSERVE_PROMOTE: "观摩推广工时",
    LOCAL: "本地",
    BUSINESS_TRIP: "出差",
    REMOTE: "异地办公",
    LEAVE: "休假",
    APPROVED: "已通过",
    LOCKED: "已锁定",
  })[value] || value;
const notificationHealthLabel = (value: string) =>
  ({
    mock: "模拟通知",
    webhook: "群机器人 Webhook",
    "webhook-not-configured": "群机器人未配置",
    app: "飞书应用私聊",
    "app-not-configured": "飞书应用未配置",
  })[value] || value;
const directoryHealthLabel = (value: string) =>
  ({
    "mock-ok": "模拟组织架构",
    "app-configured": "飞书组织架构已配置",
    "app-not-configured": "飞书组织架构未配置",
  })[value] || value;
const integrationNotificationTypeLabel = (value: string) =>
  ({
    WORKLOG_APPROVAL: "工时审批提醒",
    WORKLOG_FILL_REMINDER: "工时填报提醒",
    WORKLOG_FILL_REMINDER_T1: "工时补填提醒（T-1）",
    SETTLEMENT_APPROVED: "合同收付款审批结果",
    PAYMENT_RESULT: "合同付款单审批结果",
    EXPENSE_APPROVAL: "项目费用审批提醒",
    EXPENSE_RESULT: "项目费用审批结果",
    EXPENSE_PAYMENT: "项目费用支付提醒",
    PENDING_PAYMENT_REVIEW: "合同付款待复核",
    PENDING_EXPENSE_REVIEW: "项目费用待复核",
    PENDING_LABOR_REVIEW: "人工成本待复核",
    COST_REVIEW_RESULT: "费用复核结果",
    COST_BUDGET_NEAR: "成本预算预警",
    COST_BUDGET_OVER: "成本预算超支",
    STAGE_UPCOMING: "合同阶段临期",
    STAGE_DUE: "合同阶段到期",
    STAGE_OVERDUE: "合同阶段逾期",
    PENDING_RECEIPT: "待审批合同收款单",
    PENDING_PAYMENT: "待审批合同付款单",
  })[value] || value;
const integrationNotificationStatusLabel = (value: string) =>
  ({ SENT: "发送成功", FAILED: "发送失败", PENDING: "发送中", SKIPPED: "策略关闭" })[value] || value;
const integrationNotificationStatusClass = (value: string) =>
  ({ SENT: "success", FAILED: "danger", PENDING: "warning", SKIPPED: "neutral" })[value] || "neutral";
const integrationNotificationRows = computed(() => integrationOverview.value?.notifications || []);
const integrationPolicyGroups = computed(() => {
  const groups: Array<{
    key: string;
    label: string;
    description: string;
    items: NotificationPolicy[];
  }> = [
    {
      key: "approval",
      label: "审批提醒",
      description: "让审批人和申请人及时知道单据状态。",
      items: [],
    },
    {
      key: "stage",
      label: "合同阶段",
      description: "围绕应收应付阶段发送临期、到期和逾期提醒。",
      items: [],
    },
    {
      key: "warning",
      label: "经营预警",
      description: "预算接近上限或超支时提醒项目负责人。",
      items: [],
    },
  ];
  // 工时填报提醒和 T-1 补漏提醒有独立的配置卡片，不混在通用策略里，避免同一项两处可改。
  for (const policy of integrationPolicies.value) {
    if (policy.notification_type === WORKLOG_FILL_REMINDER || policy.notification_type === WORKLOG_FILL_REMINDER_T1)
      continue;
    const group = policy.notification_type.startsWith("STAGE_")
      ? groups[1]
      : policy.notification_type.startsWith("COST_")
        ? groups[2]
        : groups[0];
    group.items.push(policy);
  }
  return groups.filter((group) => group.items.length);
});
const openIntegrationNotification = async (item: IntegrationNotification) => {
  try {
    selectedIntegrationNotification.value = await api<IntegrationNotification>(
      `/api/v1/integrations/notifications/${item.id}?record_kind=${item.record_kind || "system"}`,
    );
  } catch {
    selectedIntegrationNotification.value = item;
  }
};
const closeIntegrationNotification = () => {
  selectedIntegrationNotification.value = null;
};
const openIntegrationSync = (item: OrgSyncLog) => {
  selectedIntegrationSync.value = item;
};
const closeIntegrationSync = () => {
  selectedIntegrationSync.value = null;
};
const notificationPolicyDescription = (type: string) =>
  ({
    WORKLOG_APPROVAL: "工时提交后通知项目审批人，通知失败不改变本地审批状态。",
    SETTLEMENT_APPROVED: "合同收款单或合同付款单审批通过后通知申请人，帮助及时核对入账结果。",
    COST_BUDGET_NEAR: "项目总预算达到预警线时通知项目负责人。",
    COST_BUDGET_OVER: "项目总预算超支时通知项目负责人。",
    STAGE_UPCOMING: "合同阶段进入提前提醒窗口时通知项目负责人。",
    STAGE_DUE: "合同阶段到期且仍有余额时通知项目负责人。",
    STAGE_OVERDUE: "合同阶段逾期且仍有余额时通知项目负责人。",
    PENDING_RECEIPT: "存在待审批合同收款单时通知有权限的出纳人员。",
    PENDING_PAYMENT: "合同付款进入新审批节点时通知该节点全部候选人。",
    PENDING_PAYMENT_REVIEW: "合同付款提交费用复核后通知费用复核岗位成员。",
    PENDING_EXPENSE_REVIEW: "项目费用提交复核后通知费用复核岗位成员。",
    PENDING_LABOR_REVIEW: "人工成本结转提交复核后通知费用复核岗位成员。",
    COST_REVIEW_RESULT: "费用复核通过或驳回后通知申请人。",
    PAYMENT_RESULT: "合同付款被驳回或由出纳确认支付后通知申请人。",
    WORKLOG_FILL_REMINDER: "每个工作日按设定时刻提醒成员填报工时，已填报的人员自动跳过。",
    WORKLOG_FILL_REMINDER_T1: "每个工作日按设定时刻检查上一个工作日漏填的工时并提醒补填，已补填的人员自动跳过。",
  } as Record<string, string>)[type] || "该业务事件的飞书通知策略。";
const WORKLOG_FILL_REMINDER = "WORKLOG_FILL_REMINDER";
// v3.0.81：T-1 补漏提醒，提醒补填上一个工作日漏填的工时。
const WORKLOG_FILL_REMINDER_T1 = "WORKLOG_FILL_REMINDER_T1";
const parseReminderTargets = (raw?: string | null): number[] => {
  if (!raw) return [];
  try {
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed.filter((item) => typeof item === "number") : [];
  } catch {
    return [];
  }
};
const reminderTimeText = (policy: NotificationPolicy) => {
  const slots = (policy.schedule_time || "")
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
  return slots.length ? slots.join("、") : "未设置时刻";
};
const reminderScopeText = (policy: NotificationPolicy) => {
  const count = parseReminderTargets(policy.target_ids).length;
  if (policy.target_scope === "DEPARTMENT") return `指定部门 ${count} 个`;
  if (policy.target_scope === "USER") return `指定人员 ${count} 人`;
  return "全部在职人员";
};
const splitReminderTimes = (raw?: string | null) =>
  (raw || "")
    .split(",")
    .map((item) => item.trim())
    .filter((item) => /^([01]\d|2[0-3]):[0-5]\d$/.test(item))
    .sort();
const worklogReminderEditing = ref(false);
const worklogReminderSaving = ref(false);
const reminderTimeInput = ref("");
const reminderUserKeyword = ref("");
const worklogReminderDraft = reactive({
  enabled: false,
  send_channel: "app" as "app" | "webhook" | "mock",
  times: [] as string[],
  target_scope: "ALL" as "ALL" | "DEPARTMENT" | "USER",
  target_id_list: [] as number[],
  only_unfilled: true,
});
const worklogReminderPolicy = computed(
  () => integrationPolicies.value.find((item) => item.notification_type === WORKLOG_FILL_REMINDER) || null,
);
const activeReminderTimes = computed(() =>
  worklogReminderEditing.value
    ? [...worklogReminderDraft.times].sort()
    : splitReminderTimes(worklogReminderPolicy.value?.schedule_time),
);
const activeReminderScope = computed<"ALL" | "DEPARTMENT" | "USER">(() =>
  worklogReminderEditing.value
    ? worklogReminderDraft.target_scope
    : ((worklogReminderPolicy.value?.target_scope || "ALL") as "ALL" | "DEPARTMENT" | "USER"),
);
const activeReminderIds = computed(() =>
  worklogReminderEditing.value
    ? worklogReminderDraft.target_id_list
    : parseReminderTargets(worklogReminderPolicy.value?.target_ids),
);
const reminderTargetText = computed(() => {
  const ids = activeReminderIds.value;
  if (activeReminderScope.value === "ALL") return `全部在职人员（${demoUsers.value.length} 人）`;
  if (activeReminderScope.value === "DEPARTMENT") {
    const names = departments.value
      .filter((item) => ids.includes(item.id))
      .map((item) => item.name);
    if (!names.length) return "未选择部门";
    return names.length > 3 ? `${names.slice(0, 3).join("、")} 等 ${names.length} 个部门` : `${names.join("、")}（${names.length} 个部门）`;
  }
  const names = demoUsers.value
    .filter((item) => ids.includes(item.id))
    .map((item) => item.name);
  if (!names.length) return "未选择人员";
  return names.length > 4 ? `${names.slice(0, 4).join("、")} 等 ${names.length} 人` : `${names.join("、")}（${names.length} 人）`;
});
const nextReminderText = computed(() => {
  const times = activeReminderTimes.value;
  if (!times.length) return "尚未设置提醒时刻";
  const now = new Date();
  const weekdayNames = ["周日", "周一", "周二", "周三", "周四", "周五", "周六"];
  for (let offset = 0; offset < 9; offset += 1) {
    const day = new Date(now.getTime() + offset * 86400000);
    const weekday = day.getDay();
    if (weekday === 0 || weekday === 6) continue;
    const slot = times[0];
    const [hour, minute] = slot.split(":").map(Number);
    if (offset === 0 && hour * 60 + minute <= now.getHours() * 60 + now.getMinutes()) continue;
    return `${day.getMonth() + 1}月${day.getDate()}日 ${weekdayNames[weekday]} ${slot}`;
  }
  return `下一个工作日 ${times[0]}`;
});
const filteredReminderUsers = computed(() => {
  const keyword = reminderUserKeyword.value.trim();
  if (!keyword) return demoUsers.value;
  return demoUsers.value.filter(
    (item) => item.name.includes(keyword) || (item.department_name || "").includes(keyword),
  );
});
const startWorklogReminderEdit = () => {
  const policy = worklogReminderPolicy.value;
  if (!policy) return;
  worklogReminderDraft.enabled = policy.enabled;
  worklogReminderDraft.send_channel = (policy.send_channel || "app") as "app" | "webhook" | "mock";
  worklogReminderDraft.times = splitReminderTimes(policy.schedule_time);
  worklogReminderDraft.target_scope = (policy.target_scope || "ALL") as "ALL" | "DEPARTMENT" | "USER";
  worklogReminderDraft.target_id_list = parseReminderTargets(policy.target_ids);
  worklogReminderDraft.only_unfilled = policy.only_unfilled !== false;
  reminderTimeInput.value = "";
  reminderUserKeyword.value = "";
  worklogReminderEditing.value = true;
};
const cancelWorklogReminderEdit = () => {
  if (worklogReminderSaving.value) return;
  worklogReminderEditing.value = false;
};
const addReminderTime = (value?: string) => {
  const slot = (value ?? reminderTimeInput.value).trim();
  if (!/^([01]\d|2[0-3]):[0-5]\d$/.test(slot)) {
    if (!value) errorMessage.value = "请填写 24 小时制时刻，例如 09:00";
    return;
  }
  if (worklogReminderDraft.times.includes(slot)) {
    if (!value) errorMessage.value = `已存在 ${slot} 这个时刻`;
    return;
  }
  if (worklogReminderDraft.times.length >= 6) {
    errorMessage.value = "最多设置 6 个提醒时刻";
    return;
  }
  worklogReminderDraft.times = [...worklogReminderDraft.times, slot].sort();
  reminderTimeInput.value = "";
};
const removeReminderTime = (index: number) => {
  worklogReminderDraft.times = worklogReminderDraft.times.filter((_item, current) => current !== index);
};
const toggleReminderTarget = (id: number) => {
  worklogReminderDraft.target_id_list = worklogReminderDraft.target_id_list.includes(id)
    ? worklogReminderDraft.target_id_list.filter((item) => item !== id)
    : [...worklogReminderDraft.target_id_list, id];
};
const applyReminderPolicy = (policy: NotificationPolicy, message: string) => {
  integrationPolicies.value = integrationPolicies.value.map((item) =>
    item.notification_type === WORKLOG_FILL_REMINDER ? policy : item,
  );
  if (integrationOverview.value) integrationOverview.value.policies = integrationPolicies.value;
  successMessage.value = message;
};
const saveWorklogReminder = async () => {
  if (worklogReminderSaving.value) return;
  const policy = worklogReminderPolicy.value;
  if (!policy) return;
  if (!worklogReminderDraft.times.length) {
    errorMessage.value = "请至少添加一个提醒时刻";
    return;
  }
  if (worklogReminderDraft.target_scope !== "ALL" && !worklogReminderDraft.target_id_list.length) {
    errorMessage.value = worklogReminderDraft.target_scope === "DEPARTMENT" ? "请选择至少一个部门" : "请选择至少一名人员";
    return;
  }
  worklogReminderSaving.value = true;
  try {
    const updated = await api<NotificationPolicy>(`/api/v1/integrations/policies/${WORKLOG_FILL_REMINDER}`, {
      method: "PATCH",
      body: JSON.stringify({
        enabled: worklogReminderDraft.enabled,
        send_channel: worklogReminderDraft.send_channel,
        remind_days_before: 0,
        schedule_time: [...worklogReminderDraft.times].sort().join(","),
        target_scope: worklogReminderDraft.target_scope,
        target_ids: JSON.stringify(worklogReminderDraft.target_scope === "ALL" ? [] : worklogReminderDraft.target_id_list),
        only_unfilled: worklogReminderDraft.only_unfilled,
      }),
    });
    applyReminderPolicy(updated, "工时填报提醒已保存");
    worklogReminderEditing.value = false;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "工时填报提醒保存失败";
  } finally {
    worklogReminderSaving.value = false;
  }
};
const toggleWorklogReminderEnabled = async () => {
  const policy = worklogReminderPolicy.value;
  if (!policy || worklogReminderSaving.value) return;
  worklogReminderSaving.value = true;
  try {
    const updated = await api<NotificationPolicy>(`/api/v1/integrations/policies/${WORKLOG_FILL_REMINDER}`, {
      method: "PATCH",
      body: JSON.stringify({
        enabled: !policy.enabled,
        send_channel: policy.send_channel || "app",
        remind_days_before: policy.remind_days_before || 0,
        schedule_time: policy.schedule_time || "",
        target_scope: policy.target_scope || "ALL",
        target_ids: policy.target_ids || "[]",
        only_unfilled: policy.only_unfilled !== false,
      }),
    });
    applyReminderPolicy(updated, updated.enabled ? "工时填报提醒已启用" : "工时填报提醒已停用");
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "工时填报提醒状态更新失败";
  } finally {
    worklogReminderSaving.value = false;
  }
};
const runWorklogFillReminder = async () => {
  if (worklogReminderRunning.value) return;
  worklogReminderRunning.value = true;
  try {
    const result = await api<WorklogFillReminderResult>("/api/v1/integrations/worklog-fill-reminder/run", {
      method: "POST",
    });
    successMessage.value = `填报提醒已发送：成功 ${result.sent} 条，失败 ${result.failed} 条，跳过 ${result.skipped} 人`;
    await refreshIntegrationOverview();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "填报提醒发送失败";
  } finally {
    worklogReminderRunning.value = false;
  }
};
const createReminderCard = (config: { type: string; label: string; runPath: string; conditionText: string }) => {
  const editing = ref(false);
  const saving = ref(false);
  const running = ref(false);
  const timeInput = ref("");
  const userKeyword = ref("");
  const draft = reactive({
    enabled: false,
    send_channel: "app" as "app" | "webhook" | "mock",
    times: [] as string[],
    target_scope: "ALL" as "ALL" | "DEPARTMENT" | "USER",
    target_id_list: [] as number[],
    only_unfilled: true,
  });
  const policy = computed(
    () => integrationPolicies.value.find((item) => item.notification_type === config.type) || null,
  );
  const activeTimes = computed(() =>
    editing.value ? [...draft.times].sort() : splitReminderTimes(policy.value?.schedule_time),
  );
  const activeScope = computed<"ALL" | "DEPARTMENT" | "USER">(() =>
    editing.value ? draft.target_scope : ((policy.value?.target_scope || "ALL") as "ALL" | "DEPARTMENT" | "USER"),
  );
  const activeIds = computed(() =>
    editing.value ? draft.target_id_list : parseReminderTargets(policy.value?.target_ids),
  );
  const targetText = computed(() => {
    const ids = activeIds.value;
    if (activeScope.value === "ALL") return `全部在职人员（${demoUsers.value.length} 人）`;
    if (activeScope.value === "DEPARTMENT") {
      const names = departments.value.filter((item) => ids.includes(item.id)).map((item) => item.name);
      if (!names.length) return "未选择部门";
      return names.length > 3 ? `${names.slice(0, 3).join("、")} 等 ${names.length} 个部门` : `${names.join("、")}（${names.length} 个部门）`;
    }
    const names = demoUsers.value.filter((item) => ids.includes(item.id)).map((item) => item.name);
    if (!names.length) return "未选择人员";
    return names.length > 4 ? `${names.slice(0, 4).join("、")} 等 ${names.length} 人` : `${names.join("、")}（${names.length} 人）`;
  });
  const nextText = computed(() => {
    const times = activeTimes.value;
    if (!times.length) return "尚未设置提醒时刻";
    const now = new Date();
    const weekdayNames = ["周日", "周一", "周二", "周三", "周四", "周五", "周六"];
    for (let offset = 0; offset < 9; offset += 1) {
      const day = new Date(now.getTime() + offset * 86400000);
      const weekday = day.getDay();
      if (weekday === 0 || weekday === 6) continue;
      const slot = times[0];
      const [hour, minute] = slot.split(":").map(Number);
      if (offset === 0 && hour * 60 + minute <= now.getHours() * 60 + now.getMinutes()) continue;
      return `${day.getMonth() + 1}月${day.getDate()}日 ${weekdayNames[weekday]} ${slot}`;
    }
    return `下一个工作日 ${times[0]}`;
  });
  const filteredUsers = computed(() => {
    const keyword = userKeyword.value.trim();
    if (!keyword) return demoUsers.value;
    return demoUsers.value.filter(
      (item) => item.name.includes(keyword) || (item.department_name || "").includes(keyword),
    );
  });
  const applyUpdated = (updated: NotificationPolicy) => {
    integrationPolicies.value = integrationPolicies.value.map((item) =>
      item.notification_type === config.type ? updated : item,
    );
    if (integrationOverview.value) integrationOverview.value.policies = integrationPolicies.value;
  };
  const startEdit = () => {
    const current = policy.value;
    if (!current) return;
    draft.enabled = current.enabled;
    draft.send_channel = (current.send_channel || "app") as "app" | "webhook" | "mock";
    draft.times = splitReminderTimes(current.schedule_time);
    draft.target_scope = (current.target_scope || "ALL") as "ALL" | "DEPARTMENT" | "USER";
    draft.target_id_list = parseReminderTargets(current.target_ids);
    draft.only_unfilled = current.only_unfilled !== false;
    timeInput.value = "";
    userKeyword.value = "";
    editing.value = true;
  };
  const cancelEdit = () => {
    if (saving.value) return;
    editing.value = false;
  };
  const addTime = (value?: string) => {
    const slot = (value ?? timeInput.value).trim();
    if (!/^([01]\d|2[0-3]):[0-5]\d$/.test(slot)) {
      if (!value) errorMessage.value = "请填写 24 小时制时刻，例如 09:00";
      return;
    }
    if (draft.times.includes(slot)) {
      if (!value) errorMessage.value = `已存在 ${slot} 这个时刻`;
      return;
    }
    if (draft.times.length >= 6) {
      errorMessage.value = "最多设置 6 个提醒时刻";
      return;
    }
    draft.times = [...draft.times, slot].sort();
    timeInput.value = "";
  };
  const removeTime = (index: number) => {
    draft.times = draft.times.filter((_item, current) => current !== index);
  };
  const toggleTarget = (id: number) => {
    draft.target_id_list = draft.target_id_list.includes(id)
      ? draft.target_id_list.filter((item) => item !== id)
      : [...draft.target_id_list, id];
  };
  const save = async () => {
    if (saving.value) return;
    if (!policy.value) return;
    if (!draft.times.length) {
      errorMessage.value = "请至少添加一个提醒时刻";
      return;
    }
    if (draft.target_scope !== "ALL" && !draft.target_id_list.length) {
      errorMessage.value = draft.target_scope === "DEPARTMENT" ? "请选择至少一个部门" : "请选择至少一名人员";
      return;
    }
    saving.value = true;
    try {
      const updated = await api<NotificationPolicy>(`/api/v1/integrations/policies/${config.type}`, {
        method: "PATCH",
        body: JSON.stringify({
          enabled: draft.enabled,
          send_channel: draft.send_channel,
          remind_days_before: 0,
          schedule_time: [...draft.times].sort().join(","),
          target_scope: draft.target_scope,
          target_ids: JSON.stringify(draft.target_scope === "ALL" ? [] : draft.target_id_list),
          only_unfilled: draft.only_unfilled,
        }),
      });
      applyUpdated(updated);
      successMessage.value = `${config.label}已保存`;
      editing.value = false;
    } catch (error) {
      errorMessage.value = error instanceof Error ? error.message : `${config.label}保存失败`;
    } finally {
      saving.value = false;
    }
  };
  const toggleEnabled = async () => {
    const current = policy.value;
    if (!current || saving.value) return;
    saving.value = true;
    try {
      const updated = await api<NotificationPolicy>(`/api/v1/integrations/policies/${config.type}`, {
        method: "PATCH",
        body: JSON.stringify({
          enabled: !current.enabled,
          send_channel: current.send_channel || "app",
          remind_days_before: current.remind_days_before || 0,
          schedule_time: current.schedule_time || "",
          target_scope: current.target_scope || "ALL",
          target_ids: current.target_ids || "[]",
          only_unfilled: current.only_unfilled !== false,
        }),
      });
      applyUpdated(updated);
      successMessage.value = updated.enabled ? `${config.label}已启用` : `${config.label}已停用`;
    } catch (error) {
      errorMessage.value = error instanceof Error ? error.message : `${config.label}状态更新失败`;
    } finally {
      saving.value = false;
    }
  };
  const run = async () => {
    if (running.value) return;
    running.value = true;
    try {
      const result = await api<WorklogFillReminderResult>(config.runPath, { method: "POST" });
      successMessage.value = `${config.label}已发送：成功 ${result.sent} 条，失败 ${result.failed} 条，跳过 ${result.skipped} 人`;
      await refreshIntegrationOverview();
    } catch (error) {
      errorMessage.value = error instanceof Error ? error.message : `${config.label}发送失败`;
    } finally {
      running.value = false;
    }
  };
  return {
    editing,
    saving,
    running,
    timeInput,
    userKeyword,
    draft,
    policy,
    activeTimes,
    activeScope,
    activeIds,
    targetText,
    nextText,
    filteredUsers,
    startEdit,
    cancelEdit,
    addTime,
    removeTime,
    toggleTarget,
    save,
    toggleEnabled,
    run,
  };
};
// reactive 包装后才能直接在模板里解包内部的 ref。
const t1Reminder = reactive(
  createReminderCard({
    type: WORKLOG_FILL_REMINDER_T1,
    label: "工时补填提醒",
    runPath: "/api/v1/integrations/worklog-fill-reminder-t1/run",
    conditionText: "只提醒上一个工作日还没有填报的人",
  }),
);
const openIntegrationNotificationSource = async () => {
  const item = selectedIntegrationNotification.value;
  if (!item || !item.source_id) return;
  if (item.source_type === "PROJECT") {
    closeIntegrationNotification();
    await openProjectDetail({ id: item.source_id } as Project);
  } else if (item.source_type === "receipt" && canManage("receipts")) {
    closeIntegrationNotification();
    try {
      selectedReceipt.value = await api<Receipt>(`/api/v1/receipts/${item.source_id}`);
      go("receiptDetail");
    } catch (error) {
      errorMessage.value = error instanceof Error ? error.message : "合同收款单详情加载失败";
    }
  } else if (item.source_type === "payment" && canManage("payments")) {
    closeIntegrationNotification();
    try {
      selectedPayment.value = await api<Payment>(`/api/v1/payments/${item.source_id}`);
      go("paymentDetail");
    } catch (error) {
      errorMessage.value = error instanceof Error ? error.message : "合同付款单详情加载失败";
    }
  } else if (
    item.source_type === "project_cost_project_expense" ||
    item.source_type === "project_cost_personnel_cost"
  ) {
    closeIntegrationNotification();
    try {
      await openExpenseDetail({ id: item.source_id });
    } catch (error) {
      errorMessage.value = error instanceof Error ? error.message : "成本单详情加载失败";
    }
  }
};
const integrationNotificationTypes = computed(() =>
  [...new Set([
    ...integrationPolicies.value.map((item) => item.notification_type),
    ...(integrationOverview.value?.notifications || []).map((item) => item.notification_type),
  ])],
);
const integrationNotificationUrl = () => {
  const params = new URLSearchParams({
    page: String(integrationNotificationPage.value),
    page_size: String(integrationNotificationPageSize.value),
  });
  if (integrationNotificationType.value) params.set("notification_type", integrationNotificationType.value);
  if (integrationNotificationStatus.value) params.set("status", integrationNotificationStatus.value);
  return `/api/v1/integrations/notifications?${params.toString()}`;
};
const refreshIntegrationNotifications = async () => {
  const result = await api<IntegrationNotificationList>(integrationNotificationUrl());
  integrationNotificationPageCount.value = result.page_count;
  integrationNotificationTotal.value = result.total;
  if (integrationOverview.value) {
    integrationOverview.value.notifications = result.items;
    integrationOverview.value.notification_total = result.total;
  }
};
const refreshIntegrationSyncLogs = async () => {
  const result = await api<OrgSyncLogList>(
    `/api/v1/integrations/sync-logs?page=${integrationSyncPage.value}&page_size=20`,
  );
  integrationSyncPageCount.value = result.page_count;
  integrationSyncTotal.value = result.total;
  if (integrationOverview.value) integrationOverview.value.sync_logs = result.items;
};
const refreshIntegrationOverview = async () => {
  if (!canManage("integrations")) return;
  integrationOverviewLoading.value = true;
  try {
    const result = await api<IntegrationOverview>("/api/v1/integrations/overview");
    integrationOverview.value = result;
    integrationHealth.value = result.health;
    integrationPolicies.value = result.policies || [];
    await refreshIntegrationNotifications();
    await refreshIntegrationSyncLogs();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "集成数据加载失败";
  } finally {
    integrationOverviewLoading.value = false;
  }
};
const queryIntegrationOverview = () => {
  integrationNotificationPage.value = 1;
  integrationSyncPage.value = 1;
  void refreshIntegrationOverview();
};
const queryIntegrationNotifications = () => {
  integrationNotificationPage.value = 1;
  void refreshIntegrationNotifications().catch((error) => {
    errorMessage.value = error instanceof Error ? error.message : "通知记录加载失败";
  });
};
const changeIntegrationNotificationPage = (pageNumber: number) => {
  integrationNotificationPage.value = pageNumber;
  void refreshIntegrationNotifications().catch((error) => {
    errorMessage.value = error instanceof Error ? error.message : "通知记录加载失败";
  });
};
const changeIntegrationSyncPage = (pageNumber: number) => {
  integrationSyncPage.value = pageNumber;
  void refreshIntegrationSyncLogs().catch((error) => {
    errorMessage.value = error instanceof Error ? error.message : "同步记录加载失败";
  });
};
const openIntegrationPolicyEditor = () => {
  integrationPolicyDraft.value = integrationPolicies.value.map((policy) => ({
    ...policy,
    schedule_time: policy.schedule_time ?? "",
    target_id_list: parseReminderTargets(policy.target_ids),
  }));
  integrationPolicyEditOpen.value = true;
};
const closeIntegrationPolicyEditor = () => {
  if (integrationPolicyBatchSaving.value) return;
  integrationPolicyEditOpen.value = false;
  integrationPolicyDraft.value = [];
};
const saveIntegrationPolicies = async () => {
  if (integrationPolicyBatchSaving.value) return;
  integrationPolicyBatchSaving.value = true;
  try {
    const result = await api<{ items: NotificationPolicy[] }>("/api/v1/integrations/policies", {
      method: "PUT",
      body: JSON.stringify({
        items: integrationPolicyDraft.value.map((policy) => ({
          notification_type: policy.notification_type,
          enabled: policy.enabled,
          send_channel: policy.send_channel,
          remind_days_before: policy.remind_days_before,
          schedule_time: policy.schedule_time ?? "",
          target_scope: policy.target_scope || "ALL",
          target_ids: JSON.stringify(policy.target_id_list || []),
          only_unfilled: Boolean(policy.only_unfilled),
        })),
      }),
    });
    integrationPolicies.value = result.items;
    if (integrationOverview.value) integrationOverview.value.policies = result.items;
    integrationPolicyEditOpen.value = false;
    integrationPolicyDraft.value = [];
    successMessage.value = "通知策略已统一保存";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "通知策略统一保存失败";
  } finally {
    integrationPolicyBatchSaving.value = false;
  }
};
const retryIntegrationNotification = async (item: IntegrationNotification) => {
  if (item.status === "SENT") return;
  try {
    await api<IntegrationNotification>(
      `/api/v1/integrations/notifications/${item.id}/retry?record_kind=${item.record_kind || "system"}`,
      { method: "POST" },
    );
    await refreshIntegrationOverview();
    successMessage.value = "通知已重新发送";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "通知重试失败";
  }
};
const openBoardAgingBucket = (title: string, bucket: ProjectBoardAgingBucket) => {
  if (!bucket.items.length) return;
  selectedBoardAgingBucket.value = { title, bucket };
};
const closeBoardAgingBucket = () => {
  selectedBoardAgingBucket.value = null;
};
const openBoardAgingItem = async (item: ProjectBoardAgingBucket["items"][number]) => {
  closeBoardAgingBucket();
  await openProjectDetail({ id: item.project_id } as Project);
  projectDetailTab.value = "finance";
  analysisSettlementTab.value = "income";
  await nextTick();
  const target = document.getElementById(`analysis-stage-${item.stage_id}`);
  target?.scrollIntoView({ behavior: "smooth", block: "center" });
};
const isSelfApprover = computed(
  () => isProjectWorkType(form.work_type) && selectedProject.value?.approver_user_id === activeUserId.value,
);
const actualApproverName = computed(() => {
  if (!isProjectWorkType(form.work_type)) return "提交后按部门负责人确定";
  const project = selectedProject.value;
  if (!project) return "未配置";
  if (project.approver_user_id === activeUserId.value)
    return (
      project.leader_name ||
      (project.leader_user_id
        ? userName(project.leader_user_id)
        : "请先配置上级领导")
    );
  return project.approver_name || "未配置";
});

const loadWorklogProjectOptions = async (workType: string, preferredProjectId = 0) => {
  if (!isProjectWorkType(workType)) {
    worklogProjectOptions.value = [];
    form.project_id = 0;
    return;
  }
  const requestId = ++worklogProjectOptionsRequest;
  worklogProjectOptionsLoading.value = true;
  try {
    const options = await api<WorklogProjectOption[]>(
      `/api/v1/worklogs/project-options?work_type=${encodeURIComponent(workType)}`,
    );
    if (requestId !== worklogProjectOptionsRequest) return;
    worklogProjectOptions.value = options;
    const targetId = preferredProjectId || Number(form.project_id);
    form.project_id = options.some((option) => option.project_id === targetId)
      ? targetId
      : options[0]?.project_id || 0;
  } catch (error) {
    if (requestId !== worklogProjectOptionsRequest) return;
    worklogProjectOptions.value = [];
    form.project_id = 0;
    errorMessage.value = error instanceof Error ? error.message : "可填报项目加载失败";
  } finally {
    if (requestId === worklogProjectOptionsRequest) worklogProjectOptionsLoading.value = false;
  }
};

const openEditor = async (item?: Worklog | null, presetDate = applicationDate()) => {
  editingId.value = item?.id || null;
  projectQuery.value = "";
  projectPickerOpen.value = false;
  if (item)
    Object.assign(form, {
      project_id: item.project_id || 0,
      project_type:
        projects.value.find((project) => project.id === item.project_id)
          ?.project_type ||
        requiredProjectCategoryForWorkType(item.work_type) ||
        projectCategoryOptions.value[0]?.value ||
        "RND_PROJECT",
      stage: item.stage,
      work_type: item.work_type,
      work_status: item.work_status,
      fill_date: item.fill_date || item.start_date,
      start_date: item.start_date,
      end_date: item.end_date,
      quantity: Number(item.quantity),
      unit: "DAY",
      description: item.description,
    });
  else
    Object.assign(form, {
      project_id: 0,
      project_type: "RND_PROJECT",
      stage: activeConfigOptions("project_stage")[0]?.value || "开发",
      work_type: workTypeOptionsForEditor.value[0]?.value || "RND_PROJECT_WORK",
      work_status: activeConfigOptions("work_status")[0]?.value || "LOCAL",
      fill_date: presetDate,
      start_date: presetDate,
      end_date: presetDate,
      quantity: 1,
      unit: "DAY",
      description: "",
    });
  await loadWorklogProjectOptions(form.work_type, item?.project_id || 0);
  if (item?.project_id && !worklogProjectOptions.value.some((option) => option.project_id === item.project_id)) {
    errorMessage.value = "原项目当前不在你的有效项目人员名单中，请重新选择项目";
  }
  go("editor");
};

const reuseLastWorklog = async () => {
  const last = lastCreatedWorklog.value;
  if (!last) return;

  const sourceProject = last.project_id
    ? projects.value.find((item) => item.id === last.project_id) || null
    : null;
  const workType = reusableWorkType(last.work_type, sourceProject?.project_type);
  const workTypeAvailable = workTypeOptionsForEditor.value.some(
    (option) => option.value === workType,
  );
  if (!workTypeAvailable) {
    successMessage.value = "";
    errorMessage.value = "上次工时类型当前不可用，请手动选择工时类型";
    return;
  }

  await loadWorklogProjectOptions(workType, last.project_id || 0);
  const project = isProjectWorkType(workType)
    ? fillableProjects.value.find((item) => item.id === last.project_id) || null
    : null;
  const workStatus = activeConfigOptions("work_status").some(
    (option) => option.value === last.work_status,
  )
    ? last.work_status
    : activeConfigOptions("work_status")[0]?.value || "LOCAL";
  const stage = activeConfigOptions("project_stage").some(
    (option) => option.value === last.stage,
  )
    ? last.stage
    : activeConfigOptions("project_stage")[0]?.value || "开发";

  Object.assign(form, {
    project_id: project?.id || 0,
    project_type:
      project?.project_type ||
      requiredProjectCategoryForWorkType(workType) ||
      projectCategoryOptions.value[0]?.value ||
      "RND_PROJECT",
    stage,
    work_type: workType,
    work_status: workStatus,
    description: last.description,
  });
  projectQuery.value = "";
  projectPickerOpen.value = false;

  if (isProjectWorkType(workType) && !project) {
    successMessage.value = "";
    errorMessage.value = "已带入上次工时内容，但原项目当前不可填报，请重新选择项目";
    return;
  }
  errorMessage.value = "";
  successMessage.value = "已带入上次工时内容，当前填报日期保持不变";
};

const toggleProjectPicker = async () => {
  projectPickerOpen.value = !projectPickerOpen.value;
  if (!projectPickerOpen.value) {
    projectQuery.value = "";
    return;
  }
  await nextTick();
  // 打开时定位到当前已选项目，避免长列表里找不到
  projectOptionsList.value
    ?.querySelector<HTMLElement>(".project-picker-option.is-selected")
    ?.scrollIntoView({ block: "nearest" });
  // 桌面端（精细指针）自动聚焦搜索框；触屏设备保持键盘收起，避免遮挡列表
  if (window.matchMedia?.("(pointer: fine)")?.matches) {
    projectSearchInput.value?.focus();
  }
};
const chooseProject = (project: Project) => {
  form.project_id = project.id;
  projectQuery.value = "";
  projectPickerOpen.value = false;
};
const chooseFirstFilteredProject = () => {
  const first = filteredProjects.value[0];
  if (first) chooseProject(first);
  else projectQuery.value = "";
};

const saveWorklog = async (submit: boolean) => {
  const dateError = validateWorklogDateRange(form.start_date, form.end_date);
  if (dateError) {
    errorMessage.value = dateError;
    return;
  }
  if (submit && worklogBudgetSubmitBlocked.value) {
    errorMessage.value = selectedWorklogProjectOption.value?.budget_days
      ? "本次填报将超过项目剩余人天，只能先保存草稿"
      : "项目尚未配置人天预算，只能先保存草稿";
    return;
  }
  try {
    const payload = {
      ...form,
      project_id: isProjectWorkType(form.work_type) ? form.project_id : null,
      stage: isProjectWorkType(form.work_type)
        ? form.stage
        : activeConfigOptions("project_stage").find((option) => option.value === "管理")?.value || "管理",
      fill_date: form.fill_date || form.start_date,
    };
    let item: Worklog;
    if (editingId.value)
      item = await api<Worklog>(`/api/v1/worklogs/${editingId.value}`, {
        method: "PATCH",
        body: JSON.stringify(payload),
      });
    else
      item = await api<Worklog>("/api/v1/worklogs", {
        method: "POST",
        body: JSON.stringify({ ...payload, submit }),
      });
    if (submit && editingId.value) {
      const task = await api<ApprovalTask>(
        `/api/v1/worklogs/${item.id}/submit`,
        { method: "POST" },
      );
      selectedTask.value = task;
      await refresh();
      go("detail");
      successMessage.value =
        task.notification?.status === "SENT"
          ? "已提交，飞书通知已发送"
          : "已提交，但飞书通知未发送成功";
    } else if (submit) {
      selectedTask.value = await api<ApprovalTask>(
        `/api/v1/worklogs/${item.id}/approval`,
      );
      await refresh();
      go("detail");
      successMessage.value =
        selectedTask.value.notification?.status === "SENT"
          ? "已提交，飞书通知已发送"
          : "已提交，但飞书通知未发送成功";
    } else {
      await refresh();
      go("worklogs");
      successMessage.value = "草稿已保存";
    }
  } catch (error) {
    errorMessage.value = worklogErrorMessage(error, "保存失败");
  }
};

const openTask = async (task: ApprovalTask) => {
  try {
    selectedTask.value = await api<ApprovalTask>(
      `/api/v1/approvals/${task.id}`,
    );
    go("approvalDetail");
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "审批详情加载失败";
  }
};
const openWorklog = async (item: Worklog) => {
  try {
    selectedTask.value = await api<ApprovalTask>(
      `/api/v1/worklogs/${item.id}/approval`,
    );
    go("detail");
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "工时详情加载失败";
  }
};
const openDetail = openWorklog;
const shiftWorklogCalendarMonth = (delta: number) => {
  const [yearText, monthText] = worklogCalendarMonth.value.split("-");
  const date = new Date(Date.UTC(Number(yearText), Number(monthText) - 1 + delta, 1));
  worklogCalendarMonth.value = date.toISOString().slice(0, 7);
};
const worklogCalendarStatusClass = (status: string) =>
  `calendar-status-${status.toLowerCase()}`;
const openWorklogCalendarDay = async (day: WorklogCalendarDay) => {
  if (day.has_worklog && day.worklog_id) {
    const item = worklogs.value.find((row) => row.id === day.worklog_id);
    if (item) {
      if (["DRAFT", "REJECTED"].includes(item.status)) openEditor(item);
      else await openWorklog(item);
      return;
    }
  }
  if (!day.is_workday && !window.confirm("当前日期不是工作日，是否仍要填报？")) return;
  openEditor(null, day.date);
};
const withdrawWorklog = async (item: Worklog | null = null) => {
  const target = item || selectedTask.value?.worklog || null;
  if (!target) return;
  if (!window.confirm("确定撤回这条工时审批，并恢复为草稿吗？")) return;
  try {
    await api<Worklog>(`/api/v1/worklogs/${target.id}/withdraw`, {
      method: "POST",
    });
    selectedTask.value = null;
    successMessage.value = "工时已撤回，已恢复为草稿";
    await refreshWorklogStatus();
    go("worklogs");
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "工时撤回失败";
  }
};
const toggleAllPendingApprovals = () => {
  selectedApprovalIds.value = allPendingApprovalSelected.value
    ? []
    : pendingApprovals.value.map((task) => task.id);
};
const batchProcessApprovals = async (action: "approve" | "reject") => {
  if (!selectedApprovalIds.value.length || batchApprovalBusy.value) return;
  let reason = "";
  if (action === "reject") {
    const input = window.prompt(`请输入批量驳回原因（${selectedApprovalIds.value.length} 条）`, "");
    if (!input) return;
    reason = input.trim();
    if (reason.length < 2) {
      errorMessage.value = "驳回原因至少填写 2 个字";
      return;
    }
  } else if (!window.confirm(`确认通过已选的 ${selectedApprovalIds.value.length} 条工时审批吗？`)) {
    return;
  }
  batchApprovalBusy.value = true;
  try {
    const result = await api<BatchApprovalResult>(
      `/api/v1/approvals/${action === "approve" ? "batch-approve" : "batch-reject"}`,
      {
        method: "POST",
        body: JSON.stringify(
          action === "approve"
            ? { task_ids: selectedApprovalIds.value, comment: "" }
            : { task_ids: selectedApprovalIds.value, reason },
        ),
      },
    );
    const failed = result.results.filter((item) => !item.success);
    successMessage.value =
      action === "approve"
        ? `批量通过完成：成功 ${result.success_count} 条，失败 ${result.failed_count} 条`
        : `批量驳回完成：成功 ${result.success_count} 条，失败 ${result.failed_count} 条`;
    if (failed.length) {
      errorMessage.value = failed
        .slice(0, 3)
        .map((item) => `任务 ${item.task_id}：${item.message || "处理失败"}`)
        .join("；");
    }
    selectedApprovalIds.value = [];
    await refresh();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "批量审批失败";
  } finally {
    batchApprovalBusy.value = false;
  }
};
const processTask = async (action: "approve" | "reject") => {
  if (!selectedTask.value) return;
  if (action === "reject" && rejectionReason.value.trim().length < 2) {
    errorMessage.value = "驳回原因至少填写 2 个字";
    return;
  }
  try {
    selectedTask.value = await api<ApprovalTask>(
      `/api/v1/approvals/${selectedTask.value.id}/${action}`,
      {
        method: "POST",
        body: JSON.stringify(
          action === "approve"
            ? { version: selectedTask.value.version, comment: "" }
            : {
                version: selectedTask.value.version,
                reason: rejectionReason.value,
              },
        ),
      },
    );
    rejectionReason.value = "";
    successMessage.value =
      action === "approve" ? "审批已通过" : "已驳回，提交人可以修改后重新提交";
    await refresh();
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "审批操作失败";
  }
};
const remindTask = async () => {
  if (!selectedTask.value) return;
  try {
    const notification = await api<Notification>(
      `/api/v1/approvals/${selectedTask.value.id}/remind`,
      { method: "POST" },
    );
    selectedTask.value.notification = notification;
    successMessage.value =
      notification.status === "SENT" ? "提醒已发送" : "提醒发送失败";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "提醒失败";
  }
};
const saveApprover = async (project: Project) => {
  if (!project.approver_user_id || !project.leader_user_id) {
    errorMessage.value = "请同时配置审批人和上级领导";
    return;
  }
  try {
    const updated = await api<Project>(
      `/api/v1/projects/${project.id}/approver`,
      {
        method: "PATCH",
        body: JSON.stringify({
          approver_user_id: project.approver_user_id,
          leader_user_id: project.leader_user_id,
        }),
      },
    );
    Object.assign(project, updated);
    successMessage.value = "项目审批配置已更新";
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "审批配置保存失败";
  }
};

const resetProjectForm = () => {
  editingProjectId.value = null;
  projectFormOpen.value = false;
  Object.assign(projectForm, {
    code: "",
    name: "",
    project_type:
      projectCategoryOptions.value[0]?.value || "RND_PROJECT",
    project_sub_category: null,
    owner_user_id: 0,
    department_id: 0,
    approver_user_id: 0,
    leader_user_id: 0,
    customer_id: null,
    start_date: "",
    planned_end_date: "",
    description: "",
    status: activeConfigOptions("project_status")[0]?.value || "ACTIVE",
    allow_worklog: true,
  });
};
const openProjectForm = () => {
  resetProjectForm();
  projectFormOpen.value = true;
};
const editProject = (project: Project) => {
  editingProjectId.value = project.id;
  projectFormOpen.value = true;
  Object.assign(projectForm, {
    code: project.code,
    name: project.name,
    project_type: project.project_type,
    project_sub_category: project.project_sub_category,
    owner_user_id: project.owner_user_id || 0,
    department_id: project.department_id || 0,
    approver_user_id: project.approver_user_id || 0,
    leader_user_id: project.leader_user_id || 0,
    customer_id: project.customer_id,
    start_date: project.start_date || "",
    planned_end_date: project.planned_end_date || "",
    description: project.description || "",
    status: project.status,
    allow_worklog: project.allow_worklog,
  });
  go("projects");
};
const openProjectDetail = async (project: Project) => {
  try {
    selectedManagedProject.value = await api<Project>(
      `/api/v1/projects/${project.id}`,
    );
    projectDetailTab.value = "overview";
    projectFinanceTab.value = "contracts";
    projectDetailReceipts.value = [];
    projectDetailPayments.value = [];
    resetProjectAnalysisState();
    projectAuditLogs.value = [];
    go("projectDetail");
    void loadProjectAudit();
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "项目详情加载失败";
  }
};
const openProjectBudgetModal = async (project: Project) => {
  selectedBudgetProject.value = project;
  projectBudgetModalOpen.value = true;
  const [, summary] = await Promise.all([
    loadProjectBudgetItems(project.id),
    api<ProjectWorkdayBudget>(`/api/v1/projects/${project.id}/workday-budget`),
  ]);
  projectWorkdayBudget.value = summary;
  projectWorkdayBudgetInput.value = summary.budget_days;
};
const closeProjectBudgetModal = () => {
  projectBudgetModalOpen.value = false;
  selectedBudgetProject.value = null;
  projectBudgetItems.value = [];
  projectWorkdayBudget.value = null;
};
const saveProjectWorkdayBudget = async () => {
  if (!selectedBudgetProject.value || projectWorkdayBudgetSaving.value) return;
  const value = Number(projectWorkdayBudgetInput.value || 0);
  if (value === 0 && projectWorkdayBudget.value?.budget_days !== 0) {
    const confirmed = window.confirm("将人天预算设为 0 后，项目工时只能保存草稿，不能提交。确认继续吗？");
    if (!confirmed) return;
  }
  projectWorkdayBudgetSaving.value = true;
  try {
    projectWorkdayBudget.value = await api<ProjectWorkdayBudget>(
      `/api/v1/projects/${selectedBudgetProject.value.id}/workday-budget`,
      { method: "PATCH", body: JSON.stringify({ budget_days: value }) },
    );
    projectWorkdayBudgetInput.value = projectWorkdayBudget.value.budget_days;
    successMessage.value = "项目人天预算已保存";
    await refreshProjectPage();
    if (selectedManagedProject.value?.id === selectedBudgetProject.value.id) {
      selectedManagedProject.value = await api<Project>(`/api/v1/projects/${selectedBudgetProject.value.id}`);
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "项目人天预算保存失败";
  } finally {
    projectWorkdayBudgetSaving.value = false;
  }
};
const openProjectMembersModal = async (project: Project) => {
  selectedMembersProject.value = project;
  projectMembersModalOpen.value = true;
  projectMembersKeyword.value = "";
  projectMembersIncludeInactive.value = false;
  projectMembersLoading.value = true;
  try {
    projectMembers.value = await api<ProjectMember[]>(
      `/api/v1/projects/${project.id}/members?include_inactive=true`,
    );
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "项目人员加载失败";
  } finally {
    projectMembersLoading.value = false;
  }
};
const closeProjectMembersModal = () => {
  if (organizationPickerSaving.value) return;
  organizationPickerOpen.value = false;
  projectMembersModalOpen.value = false;
  selectedMembersProject.value = null;
  projectMembers.value = [];
};
const openOrganizationPicker = () => {
  organizationPickerKeyword.value = "";
  organizationPickerDepartmentId.value = 0;
  organizationPickerSelectedIds.value = [];
  organizationPickerOpen.value = true;
};
const closeOrganizationPicker = () => {
  if (organizationPickerSaving.value) return;
  organizationPickerOpen.value = false;
  organizationPickerSelectedIds.value = [];
};
const toggleOrganizationUser = (userId: number) => {
  if (activeProjectMemberIds.value.has(userId)) return;
  const selected = organizationPickerSelectedIds.value;
  organizationPickerSelectedIds.value = selected.includes(userId)
    ? selected.filter((id) => id !== userId)
    : [...selected, userId];
};
const addSelectedProjectMembers = async () => {
  if (!selectedMembersProject.value || !organizationPickerSelectedIds.value.length) return;
  organizationPickerSaving.value = true;
  try {
    const result = await api<{ members: ProjectMember[]; added_count: number; reactivated_count: number }>(
      `/api/v1/projects/${selectedMembersProject.value.id}/members`,
      { method: "POST", body: JSON.stringify({ user_ids: organizationPickerSelectedIds.value }) },
    );
    projectMembers.value = result.members;
    organizationPickerOpen.value = false;
    organizationPickerSelectedIds.value = [];
    successMessage.value = `项目人员已更新，新增 ${result.added_count + result.reactivated_count} 人`;
    await refreshProjectPage();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "项目人员添加失败";
  } finally {
    organizationPickerSaving.value = false;
  }
};
const removeProjectMember = async (member: ProjectMember) => {
  if (!selectedMembersProject.value || member.member_role === "OWNER") return;
  const confirmed = window.confirm(
    `确认移除 ${member.user_name} 吗？移除后不能再向本项目新增或重新提交工时，历史记录不受影响。`,
  );
  if (!confirmed) return;
  try {
    await api(`/api/v1/projects/${selectedMembersProject.value.id}/members/${member.user_id}`, { method: "DELETE" });
    member.status = "INACTIVE";
    member.left_at = new Date().toISOString();
    successMessage.value = "项目人员已移除";
    await refreshProjectPage();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "项目人员移除失败";
  }
};
const projectBudgetTotals = computed(() => {
  const activeRows = projectBudgetItems.value.filter((item) => item.is_active);
  const budget = activeRows.reduce((sum, item) => sum + Number(item.budget_amount || 0), 0);
  const actual = activeRows.reduce((sum, item) => sum + Number(item.actual_amount || 0), 0);
  return {
    budget,
    actual,
    remaining: budget - actual,
    rate: budget > 0 ? (actual / budget) * 100 : null,
  };
});
const saveProjectBudgetItem = async (item: ProjectBudgetItem) => {
  if (!selectedBudgetProject.value) return;
  try {
    const updated = await api<ProjectBudgetItem>(
      `/api/v1/projects/${selectedBudgetProject.value.id}/budget-items/${item.id}`,
      {
        method: "PATCH",
        body: JSON.stringify({
          budget_amount: Number(item.budget_amount || 0),
          is_active: item.is_active,
          remark: item.remark || null,
        }),
      },
    );
    Object.assign(item, updated);
    successMessage.value = "预算项已保存";
    await refreshProjectPage();
    if (selectedManagedProject.value?.id === selectedBudgetProject.value.id) {
      selectedManagedProject.value = await api<Project>(`/api/v1/projects/${selectedBudgetProject.value.id}`);
      await refreshProjectFinance();
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "预算项保存失败";
  }
};
const initializeProjectBudgetItems = async () => {
  if (!selectedBudgetProject.value) return;
  try {
    projectBudgetItems.value = await api<ProjectBudgetItem[]>(
      `/api/v1/projects/${selectedBudgetProject.value.id}/budget-items/initialize`,
      { method: "POST" },
    );
    successMessage.value = "已按后台模板补齐预算项";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "预算项初始化失败";
  }
};
const openProjectExpenseTab = () => {
  if (!selectedManagedProject.value) return;
  projectDetailTab.value = "expenses";
  expenseFilterProject.value = selectedManagedProject.value.id;
  expensePage.value = 1;
  void refreshProjectExpenses();
};
const loadProjectAudit = async () => {
  if (!selectedManagedProject.value) return;
  try {
    projectAuditLogs.value = await api<AuditEntry[]>(
      `/api/v1/projects/${selectedManagedProject.value.id}/audit`,
    );
  } catch {
    projectAuditLogs.value = [];
  }
};
const saveProject = async () => {
  if (!canManage("projects")) {
    errorMessage.value = "你没有项目管理权限";
    return;
  }
  if (
    !projectForm.name.trim() ||
    !projectForm.owner_user_id ||
    !projectForm.department_id ||
    !projectForm.approver_user_id ||
    !projectForm.leader_user_id
  ) {
    errorMessage.value =
      "项目名称、项目部门、负责人、审批人和上级领导必须填写";
    return;
  }
  try {
    const wasEditing = Boolean(editingProjectId.value);
    const url = editingProjectId.value
      ? `/api/v1/projects/${editingProjectId.value}`
      : "/api/v1/projects";
    const payload = {
      ...projectForm,
      start_date: projectForm.start_date || null,
      planned_end_date: projectForm.planned_end_date || null,
    };
    await api<Project>(url, {
      method: editingProjectId.value ? "PATCH" : "POST",
      body: JSON.stringify(payload),
    });
    resetProjectForm();
    await refresh();
    await refreshProjectPage();
    successMessage.value = wasEditing ? "项目已更新" : "项目已创建";
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "项目保存失败";
  }
};
const deleteProject = async (project: Project) => {
  if (!canManage("projects")) {
    errorMessage.value = "你没有项目管理权限";
    return;
  }
  if (!window.confirm(`确定删除项目“${project.name}”吗？历史工时会保留。`))
    return;
  try {
    await api(`/api/v1/projects/${project.id}`, { method: "DELETE" });
    await refresh();
    successMessage.value = "项目已删除，历史记录已保留";
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "项目删除失败";
  }
};
const failPreApprovalProject = async (project: Project) => {
  if (!canManage("projects")) {
    errorMessage.value = "你没有项目管理权限";
    return;
  }
  const reason = window.prompt(`请输入“${project.name}”预立项失败原因`, "预立项未成功");
  if (reason === null) return;
  try {
    await api<Project>(`/api/v1/projects/${project.id}/pre-approval/fail`, {
      method: "POST",
      body: JSON.stringify({ reason: reason.trim() || "预立项未成功" }),
    });
    await refresh();
    await refreshProjectPage();
    successMessage.value = "项目已标记为预立项失败";
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "预立项状态更新失败";
  }
};
const convertProjectWorklogsToManagement = async (project: Project) => {
  if (!canManage("projects")) {
    errorMessage.value = "你没有项目管理权限";
    return;
  }
  try {
    const preview = await api<{
      convertible_count: number;
      total_days: number;
    }>(`/api/v1/projects/${project.id}/worklogs/convert-to-management/preview`);
    if (!preview.convertible_count) {
      successMessage.value = "该项目暂无可转换工时";
      return;
    }
    const reason = window.prompt(
      `将 ${preview.convertible_count} 条、共 ${preview.total_days} 天工时转为管理工时，请填写转换原因`,
      "预立项未成功，转为管理工时",
    );
    if (reason === null) return;
    const result = await api<{ converted_count: number }>(
      `/api/v1/projects/${project.id}/worklogs/convert-to-management`,
      {
        method: "POST",
        body: JSON.stringify({
          reason: reason.trim() || "预立项未成功，转为管理工时",
        }),
      },
    );
    await refresh();
    await refreshProjectPage();
    successMessage.value = `已转换 ${result.converted_count} 条工时`;
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "转管理工时失败";
  }
};

const expenseTypeLabel = (type: string) =>
  ({ TRAVEL: "差旅费用", INVOICE: "无合同发票", OTHER: "其他费用", PROJECT_COST: "项目费用", LABOR_COST: "人工费用结转" })[type] || type;
const expenseStatusLabel = (status: string) =>
  ({
    DRAFT: "草稿",
    PENDING_REVIEW: "待复核",
    PENDING_APPROVAL: "待复核",
    REJECTED: "已驳回",
    WITHDRAWN: "已撤回",
    APPROVED: "已审批",
    APPROVED_PENDING_PAYMENT: "待支付",
    PAID: "已支付",
    REVERSED: "已冲销",
  })[status] || status;
const expenseStatusClass = (status: string) =>
  ({ DRAFT: "neutral", PENDING_REVIEW: "warning", PENDING_APPROVAL: "warning", REJECTED: "danger", WITHDRAWN: "neutral", APPROVED: "success", APPROVED_PENDING_PAYMENT: "info", PAID: "success", REVERSED: "danger" })[status] || "neutral";

const costEntryKind = computed<"PROJECT_EXPENSE" | "PERSONNEL_COST">(() =>
  page.value === "laborCosts" ? "PERSONNEL_COST" : "PROJECT_EXPENSE",
);
const costEntryResourceKey = computed<ManagementPermission>(() =>
  costEntryKind.value === "PERSONNEL_COST" ? "labor_costs" : "project_expenses",
);
const costKindLabel = (kind: string) => (kind === "PERSONNEL_COST" ? "人工成本结转" : "项目费用");
const costEntryStatusLabel = (status: string) =>
  ({ DRAFT: "草稿", PENDING_REVIEW: "待复核", APPROVED: "已通过", REJECTED: "已驳回", REVERSED: "已冲销" })[status] || status;
const costEntryStatusClass = (status: string) =>
  ({ DRAFT: "neutral", PENDING_REVIEW: "warning", APPROVED: "success", REJECTED: "danger", REVERSED: "danger" })[status] || "neutral";

const refreshProjectExpenses = async () => {
  if (!canManage(costEntryResourceKey.value)) return;
  const params = new URLSearchParams({
    entry_kind: costEntryKind.value,
    page: String(expensePage.value),
    page_size: String(expensePageSize.value),
  });
  if (expenseFilterProject.value) params.set("project_id", String(expenseFilterProject.value));
  if (expenseFilterStatus.value) params.set("status", expenseFilterStatus.value);
  if (expenseFilterStart.value) params.set("period_start", expenseFilterStart.value);
  if (expenseFilterEnd.value) params.set("period_end", expenseFilterEnd.value);
  if (expenseFilterKeyword.value.trim()) params.set("keyword", expenseFilterKeyword.value.trim());
  if (expenseFilterMonth.value) params.set("accounting_month", expenseFilterMonth.value);
  loading.value = true;
  try {
    const result = await api<ProjectCostEntryList>(`/api/v1/project-cost-entries?${params}`);
    projectExpenses.value = result.items;
    projectExpenseTotal.value = result.total;
    costEntrySummary.value = result.summary || {};
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "项目成本单加载失败";
  } finally {
    loading.value = false;
  }
};

const resetCostEntryForm = () => {
  Object.assign(costEntryForm, {
    entry_kind: costEntryKind.value,
    project_id: projects.value[0]?.id || 0,
    budget_item_id: null,
    amount: 0,
    amount_without_tax: 0,
    tax_rate: 0,
    tax_amount: 0,
    occurred_on: applicationDate(),
    accounting_month: applicationDate().slice(0, 7),
    fill_date: applicationDate(),
    description: "",
    version: 1,
  });
  pendingExpenseFiles.value = [];
  selectedExpense.value = null;
  // 人工成本结转不需要预算项候选，避免无谓请求。
  if (costEntryForm.project_id && costEntryForm.entry_kind !== "PERSONNEL_COST") {
    void loadProjectBudgetItems(costEntryForm.project_id);
  }
};
const openExpenseForm = () => {
  resetCostEntryForm();
  expenseFormOpen.value = true;
};
const chooseExpenseFiles = (event: Event) => {
  pendingExpenseFiles.value = Array.from((event.target as HTMLInputElement).files || []);
};
const saveCostEntry = async (submit = false) => {
  const form = costEntryForm;
  if (form.entry_kind !== "PERSONNEL_COST") syncTaxFields(form, "net");
  if (!form.project_id || !form.amount) {
    errorMessage.value = `请填写项目和${form.entry_kind === "PERSONNEL_COST" ? "金额" : "含税金额"}`;
    return;
  }
  if (form.entry_kind === "PERSONNEL_COST") {
    if (!form.accounting_month) {
      errorMessage.value = "请选择会计期间";
      return;
    }
  } else if (!form.occurred_on) {
    errorMessage.value = "请选择发生日期";
    return;
  }
  expenseFormSaving.value = true;
  try {
    const payload = {
      entry_kind: form.entry_kind,
      project_id: form.project_id,
      // 人工成本结转固定归集到人工费用，不提交预算项（后端同样忽略该字段）。
      budget_item_id: form.entry_kind === "PERSONNEL_COST" ? null : form.budget_item_id || null,
      amount: form.amount,
      // 人工成本结转不涉税：金额即入账金额，税率与税额恒为 0。
      amount_without_tax: form.entry_kind === "PERSONNEL_COST" ? form.amount : form.amount_without_tax,
      tax_rate: form.entry_kind === "PERSONNEL_COST" ? 0 : form.tax_rate,
      tax_amount: form.entry_kind === "PERSONNEL_COST" ? 0 : form.tax_amount,
      occurred_on: form.entry_kind === "PERSONNEL_COST" ? null : form.occurred_on,
      accounting_month: form.entry_kind === "PERSONNEL_COST" ? form.accounting_month : null,
      description: form.description || null,
    };
    let saved = selectedExpense.value
      ? await api<ProjectCostEntry>(`/api/v1/project-cost-entries/${selectedExpense.value.id}`, { method: "PATCH", body: JSON.stringify({ ...payload, version: selectedExpense.value.version }) })
      : await api<ProjectCostEntry>("/api/v1/project-cost-entries", { method: "POST", body: JSON.stringify(payload) });
    for (const file of pendingExpenseFiles.value) {
      await uploadAttachmentFile(`/api/v1/project-cost-entries/${saved.id}/attachments`, file);
    }
    pendingExpenseFiles.value = [];
    if (submit) saved = await api<ProjectCostEntry>(`/api/v1/project-cost-entries/${saved.id}/submit`, { method: "POST" });
    selectedExpense.value = saved;
    expenseFormOpen.value = false;
    await refreshProjectExpenses();
    if (submit) go("expenseDetail");
    successMessage.value = submit ? "成本单已提交复核" : "成本单草稿已保存";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "成本单保存失败";
  } finally {
    expenseFormSaving.value = false;
  }
};

const openExpenseDetail = async (item: ProjectCostEntry | { id: number }) => {
  try {
    selectedExpense.value = await api<ProjectCostEntry>(`/api/v1/project-cost-entries/${item.id}`);
    go("expenseDetail");
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "成本单详情加载失败";
  }
};
const editCostEntry = (item: ProjectCostEntry) => {
  selectedExpense.value = item;
  Object.assign(costEntryForm, {
    entry_kind: item.entry_kind,
    project_id: item.project_id,
    budget_item_id: item.budget_item_id || null,
    amount: item.amount,
    amount_without_tax: item.amount_without_tax ?? item.amount,
    tax_rate: item.tax_rate ?? 0,
    tax_amount: item.tax_amount ?? 0,
    occurred_on: item.occurred_on || applicationDate(),
    accounting_month: item.accounting_month || applicationDate().slice(0, 7),
    // 填报日期由服务端写入且不可修改，编辑时沿用原值。
    fill_date: item.fill_date || applicationDate(),
    description: item.description || "",
    version: item.version,
  });
  pendingExpenseFiles.value = [];
  if (item.entry_kind !== "PERSONNEL_COST") void loadProjectBudgetItems(item.project_id);
  expenseFormOpen.value = true;
};
const submitCostEntry = async () => {
  const entry = selectedExpense.value;
  if (!entry) return;
  try {
    selectedExpense.value = await api<ProjectCostEntry>(`/api/v1/project-cost-entries/${entry.id}/submit`, { method: "POST" });
    await refreshProjectExpenses();
    successMessage.value = "成本单已提交复核";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "提交失败";
  }
};
const withdrawCostEntry = async (entry: ProjectCostEntry) => {
  if (!window.confirm(`确定撤回成本单 ${entry.cost_no}，并恢复为草稿吗？`)) return;
  try {
    const updated = await api<ProjectCostEntry>(`/api/v1/project-cost-entries/${entry.id}/withdraw`, { method: "POST" });
    if (selectedExpense.value?.id === updated.id) selectedExpense.value = updated;
    await refreshProjectExpenses();
    await refreshCostReview();
    successMessage.value = "成本单已撤回，可重新编辑提交";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "成本单撤回失败";
  }
};
const approveCostEntry = async () => {
  const entry = selectedExpense.value;
  if (!entry) return;
  if (costEntryApproving.value) return;
  costEntryApproving.value = true;
  try {
    selectedExpense.value = await api<ProjectCostEntry>(`/api/v1/project-cost-entries/${entry.id}/approve`, { method: "POST", body: JSON.stringify({ comment: costEntryActionComment.value || null }) });
    costEntryActionComment.value = "";
    await refreshCostReview();
    successMessage.value = "复核已通过，成本已计入项目";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "复核失败";
  } finally {
    costEntryApproving.value = false;
  }
};
const rejectCostEntry = async () => {
  const entry = selectedExpense.value;
  if (!entry) return;
  if (costEntryRejectReason.value.trim().length < 2) {
    errorMessage.value = "驳回原因至少填写 2 个字";
    return;
  }
  try {
    selectedExpense.value = await api<ProjectCostEntry>(`/api/v1/project-cost-entries/${entry.id}/reject`, { method: "POST", body: JSON.stringify({ reason: costEntryRejectReason.value.trim() }) });
    costEntryRejectReason.value = "";
    costEntryRejectOpen.value = false;
    await refreshCostReview();
    successMessage.value = "成本单已驳回";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "驳回失败";
  }
};
const reverseCostEntry = async () => {
  const entry = selectedExpense.value;
  if (!entry) return;
  try {
    selectedExpense.value = await api<ProjectCostEntry>(`/api/v1/project-cost-entries/${entry.id}/reverse`, { method: "POST", body: JSON.stringify({ reason: costEntryReverseReason.value.trim() || null }) });
    costEntryReverseReason.value = "";
    costEntryReverseOpen.value = false;
    await refreshProjectExpenses();
    successMessage.value = "成本单已冲销";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "冲销失败";
  }
};

const refreshCostReview = async () => {
  if (!canManage("cost_review")) return;
  const params = new URLSearchParams({ tab: costReviewTab.value, page: String(costReviewPage.value), page_size: "20" });
  try {
    const result = await api<CostReviewList>(`/api/v1/cost-review?${params}`);
    costReviewItems.value = result.items;
    costReviewTotal.value = result.total;
    costReviewCounts.pending = result.pending_count;
    costReviewCounts.processed = result.processed_count;
    costReviewProcessingKeys.value = new Set(
      [...costReviewProcessingKeys.value].filter((key) =>
        result.items.some((item) => `${item.kind}:${item.entry_id}` === key && item.status === "PENDING_REVIEW")
      )
    );
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "费用复核加载失败";
  }
};
const costReviewApiPath = (item: CostReviewItem) =>
  item.kind === "PAYMENT" ? `/api/v1/payments/${item.entry_id}` : `/api/v1/project-cost-entries/${item.entry_id}`;
const costReviewKey = (item: CostReviewItem) => `${item.kind}:${item.entry_id}`;
const isCostReviewProcessing = (item: CostReviewItem) => costReviewProcessingKeys.value.has(costReviewKey(item));
const openCostReviewTarget = async (item: CostReviewItem) => {
  if (item.kind === "PAYMENT") {
    await openPaymentApproval({ id: item.entry_id } as Payment);
    return;
  }
  await openExpenseDetail({ id: item.entry_id });
};
const approveCostReview = async (item: CostReviewItem) => {
  const key = costReviewKey(item);
  if (costReviewProcessingKeys.value.has(key)) return;
  costReviewProcessingKeys.value = new Set([...costReviewProcessingKeys.value, key]);
  try {
    await api(`${costReviewApiPath(item)}/approve`, { method: "POST", body: JSON.stringify({ comment: costEntryActionComment.value || null }) });
    costEntryActionComment.value = "";
    await refreshCostReview();
    successMessage.value = "复核已通过";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "复核失败";
  } finally {
    const next = new Set(costReviewProcessingKeys.value);
    next.delete(key);
    costReviewProcessingKeys.value = next;
  }
};
const rejectCostReview = async (item: CostReviewItem) => {
  costRejectTarget.value = item;
  if (costEntryRejectReason.value.trim().length < 2) {
    errorMessage.value = "驳回原因至少填写 2 个字";
    return;
  }
  try {
    await api(`${costReviewApiPath(item)}/reject`, { method: "POST", body: JSON.stringify({ reason: costEntryRejectReason.value.trim() }) });
    costEntryRejectReason.value = "";
    costEntryRejectOpen.value = false;
    await refreshCostReview();
    successMessage.value = "单据已驳回";
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "驳回失败";
  }
};

const refreshApprovalPositions = async () => {
  if (!canManage("approval_positions")) return;
  approvalPositions.value = await api<ApprovalPosition[]>("/api/v1/admin/approval-positions");
};
const approvalPositionSummary = computed(() => ({
  total: approvalPositions.value.length,
  active: approvalPositions.value.filter((item) => item.status === "ACTIVE").length,
  configured: approvalPositions.value.filter((item) => item.member_ids.length > 0).length,
  assignments: approvalPositions.value.reduce((total, item) => total + item.member_ids.length, 0),
}));
const filteredPositionUsers = computed(() => {
  const keyword = positionMemberKeyword.value.trim().toLowerCase();
  const selected = new Set(positionForm.member_ids);
  return demoUsers.value
    .filter((person) => {
      if (!keyword) return true;
      return [person.name, person.department_name, person.department_path]
        .filter(Boolean)
        .some((value) => String(value).toLowerCase().includes(keyword));
    })
    .sort((left, right) => Number(selected.has(right.id)) - Number(selected.has(left.id)) || left.name.localeCompare(right.name, "zh-CN"));
});
const editApprovalPosition = (item: ApprovalPosition) => {
  editingPosition.value = item;
  positionMemberKeyword.value = "";
  Object.assign(positionForm, { name: item.name, description: item.description || "", status: item.status, member_ids: [...item.member_ids] });
  positionFormOpen.value = true;
};
const saveApprovalPosition = async () => {
  if (!editingPosition.value) return;
  try {
    await api<ApprovalPosition>(`/api/v1/admin/approval-positions/${editingPosition.value.id}`, { method: "PUT", body: JSON.stringify(positionForm) });
    positionFormOpen.value = false;
    await refreshApprovalPositions();
    successMessage.value = "审批岗位已更新，新配置只影响后续提交";
  } catch (error) { errorMessage.value = error instanceof Error ? error.message : "审批岗位保存失败"; }
};
const syncOrgUsers = async () => {
  if (!canManage("integrations")) {
    errorMessage.value = "你没有集成与通知权限";
    return;
  }
  try {
    const result = await api<{
      status: string;
      user_count: number;
      department_count: number;
    }>("/api/v1/org/sync", { method: "POST" });
    syncSummary.value =
      result.status === "MOCK"
        ? "当前为演示组织架构，已刷新人员和部门列表"
        : `最近同步完成：${result.user_count} 名用户、${result.department_count} 个部门`;
    await refresh();
    successMessage.value = syncSummary.value;
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "组织架构同步失败";
  }
};

const loadRequestedPage = async () => {
  if (page.value === "projects") await refreshProjectPage();
  if (page.value === "projectContracts") await refreshContracts();
  if (page.value === "expenseContractAnalysis") await refreshExpenseContractAnalysis();
  if (page.value === "projectReceipts") await refreshReceipts();
  if (page.value === "receiptDetail") {
    const receiptId = Number(new URLSearchParams(window.location.search).get("id") || 0);
    if (receiptId) {
      selectedReceipt.value = await api<Receipt>(`/api/v1/receipts/${receiptId}`);
      await loadCashAttachments("RECEIPT", receiptId);
    }
  }
  if (page.value === "projectPayments") await refreshPayments();
  if (page.value === "paymentDetail") {
    const paymentId = Number(new URLSearchParams(window.location.search).get("id") || 0);
    if (paymentId) {
      selectedPayment.value = await api<Payment>(`/api/v1/payments/${paymentId}`);
      await loadCashAttachments("PAYMENT", paymentId);
    }
  }
  if (page.value === "approvalDetail") {
    const taskId = Number(new URLSearchParams(window.location.search).get("id") || 0);
    if (taskId) selectedTask.value = await api<ApprovalTask>(`/api/v1/approvals/${taskId}`);
  }
  if (page.value === "projectExpenses") {
    await refreshProjectExpenses();
  }
  if (page.value === "costReview") await refreshCostReview();
  if (page.value === "expenseDetail") {
    const expenseId = Number(new URLSearchParams(window.location.search).get("id") || 0);
    if (expenseId) selectedExpense.value = await api<ProjectCostEntry>(`/api/v1/project-cost-entries/${expenseId}`);
  }
  if (page.value === "approvalPositions") await refreshApprovalPositions();
  if (page.value === "projectBoard") {
    await refreshProjectBoard();
    await nextTick();
    await renderBoardCharts();
  }
  if (page.value === "suppliers") await refreshSuppliers();
  if (page.value === "customers") await refreshCustomers();
};

const initialize = async () => {
  authLoading.value = true;
  try {
    const response = await fetch("/api/v1/auth/config", {
      headers: authHeaders(),
      credentials: "include",
    });
    const config = (await response.json()) as AuthConfig;
    authMode.value = config.mode;
    authAppId.value = config.auth_app_id || "";
    feishuLoginEnabled.value = config.feishu_login_enabled;
    authRequired.value = config.auth_required;
    if (config.auth_required) storeAuthToken("");
    const authError = new URLSearchParams(window.location.search).get(
      "auth_error",
    );
    if (authError) {
      errorMessage.value =
        (
          {
            AUTH_STATE_INVALID: "登录链接已失效，请重新登录",
            FEISHU_AUTH_CANCELLED: "已取消飞书授权",
            FEISHU_OAUTH_FAILED: "飞书登录失败，请稍后重试",
            FEISHU_USER_NOT_SYNCED: "当前飞书用户尚未同步到工时系统",
            FEISHU_USER_INACTIVE: "当前飞书用户已停用",
          } as Record<string, string>
        )[authError] || "飞书登录失败";
      window.history.replaceState({}, document.title, window.location.pathname);
      authRequired.value = true;
    }
    if (!authRequired.value) {
      await refresh();
      await loadRequestedPage();
    }
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "认证状态加载失败";
  } finally {
    authLoading.value = false;
  }
};

const closeProjectPicker = () => {
  projectPickerOpen.value = false;
  projectQuery.value = "";
};
const closeProjectActionMenu = () => {
  projectActionMenuId.value = null;
};
const toggleProjectActionMenu = (projectId: number) => {
  projectActionMenuId.value = projectActionMenuId.value === projectId ? null : projectId;
};
const runProjectRowAction = (action: () => void | Promise<void>) => {
  closeProjectActionMenu();
  void action();
};
onMounted(() => {
  clockTimer = window.setInterval(() => {
    currentTime.value = new Date();
  }, 60000);
  window.addEventListener("resize", resizeCharts);
  document.addEventListener("click", closeProjectPicker);
  document.addEventListener("click", closeProjectActionMenu);
  initialize();
  startStatusPolling();
});
</script>

<template>
  <div v-if="authLoading" class="auth-gate">
    <section class="auth-panel">
      <span class="brand-mark">综</span>
      <h1>综合项目管理系统</h1>
      <p>正在检查飞书登录状态…</p>
    </section>
  </div>
  <div v-else-if="authRequired" class="auth-gate">
    <section class="auth-panel">
      <span class="brand-mark">综</span>
      <h1>综合项目管理系统</h1>
      <p>{{ errorMessage || "请使用飞书账号登录后继续" }}</p>
      <button
        v-if="feishuLoginEnabled"
        class="primary auth-button"
        :disabled="loading"
        @click="loginWithFeishu"
      >
        {{ loading ? "正在打开飞书授权…" : "使用飞书登录" }}
      </button>
      <p v-else class="auth-helper">飞书登录尚未完成配置，请联系系统管理员。</p>
    </section>
  </div>
  <div v-else class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <span class="brand-mark">综</span
        ><span class="brand-copy"
          ><strong>综合</strong><small>项目管理系统</small></span
        >
      </div>
      <div class="nav-label">工作台</div>
      <button
        class="nav-item"
        :class="{ active: page === 'workbench' }"
        @click="go('workbench')"
      >
        <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#home"></use></svg></span><span>工作台</span>
      </button>
      <div class="nav-label">工时管理</div>
      <button
        class="nav-item"
        :class="{ active: ['worklogs', 'editor', 'detail'].includes(page) }"
        @click="go('worklogs')"
      >
        <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#worklogs"></use></svg></span><span>我的工时</span>
      </button>
      <button
        class="nav-item"
        :class="{ active: ['approvals', 'approvalDetail'].includes(page) }"
        @click="go('approvals')"
      >
        <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#approvals"></use></svg></span>
        <span
          >工时审批
          <b v-if="pendingApprovals.length">{{
            pendingApprovals.length
          }}</b></span
        >
      </button>
      <button
        class="nav-item"
        :class="{ active: page === 'reports' }"
        @click="go('reports')"
      >
        <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#dashboard"></use></svg></span><span>工时看板</span>
      </button>
      <button
        v-if="canManage('worklogs')"
        class="nav-item"
        :class="{ active: page === 'monthlyWorklogLedger' }"
        @click="go('monthlyWorklogLedger')"
      >
        <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#ledger"></use></svg></span><span>月度台账</span>
      </button>
      <button
        v-if="canManage('worklogs')"
        class="nav-item"
        :class="{ active: page === 'adminWorklogs' }"
        @click="go('adminWorklogs')"
      >
        <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#ledger"></use></svg></span><span>工时台账</span>
      </button>
      <template v-if="canManageAny">
        <div class="nav-label">项目管理</div>
        <button
          v-if="canManage('projects')"
          class="nav-item"
          :class="{ active: ['projects', 'projectDetail'].includes(page) }"
          @click="go('projects')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#projects"></use></svg></span><span>项目管理</span>
        </button>
        <button
          v-if="canManage('contracts')"
          class="nav-item"
          :class="{ active: page === 'projectContracts' }"
          @click="go('projectContracts')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#contract"></use></svg></span><span>项目合同</span>
        </button>
        <button
          v-if="canManage('receipts')"
          class="nav-item"
          :class="{ active: page === 'projectReceipts' }"
          @click="go('projectReceipts')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#receipt"></use></svg></span><span>合同收款</span>
        </button>
        <button
          v-if="canManage('payments')"
          class="nav-item"
          :class="{ active: page === 'projectPayments' }"
          @click="go('projectPayments')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#payment"></use></svg></span><span>合同付款</span>
        </button>
        <button
          v-if="canManage('receipt_ledger')"
          class="nav-item"
          :class="{ active: page === 'receiptLedger' }"
          @click="go('receiptLedger')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#receipt"></use></svg></span><span>回款台账</span>
        </button>
        <button
          v-if="canManage('payment_plan')"
          class="nav-item"
          :class="{ active: page === 'paymentPlans' }"
          @click="go('paymentPlans')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#payment"></use></svg></span><span>付款计划</span>
        </button>
        <button
          v-if="canManage('business_analysis')"
          class="nav-item"
          :class="{ active: page === 'businessAnalysis' }"
          @click="go('businessAnalysis')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#board"></use></svg></span><span>经营分析</span>
        </button>
        <button v-if="canManage('contracts')" class="nav-item" :class="{ active: page === 'expenseContractAnalysis' }" @click="go('expenseContractAnalysis')">
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#board"></use></svg></span><span>支出合同分析</span>
        </button>
        <button
          v-if="canManage('project_expenses')"
          class="nav-item"
          :class="{ active: ['projectExpenses', 'expenseDetail'].includes(page) }"
          @click="go('projectExpenses')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#cost"></use></svg></span><span>项目费用</span>
        </button>
        <button
          v-if="canManage('labor_costs')"
          class="nav-item"
          :class="{ active: page === 'laborCosts' }"
          @click="go('laborCosts')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#cost"></use></svg></span><span>人工成本结转</span>
        </button>
        <button
          v-if="canManage('cost_review')"
          class="nav-item"
          :class="{ active: page === 'costReview' }"
          @click="go('costReview')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#cost"></use></svg></span><span>费用复核</span>
        </button>
        <button
          v-if="canManage('project_board')"
          class="nav-item"
          :class="{ active: page === 'projectBoard' }"
          @click="go('projectBoard')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#board"></use></svg></span><span>项目看板</span>
        </button>
        <button
          v-if="canManage('counterparties')"
          class="nav-item"
          :class="{ active: page === 'suppliers' }"
          @click="go('suppliers')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#supplier"></use></svg></span><span>供应商管理</span>
        </button>
        <button
          v-if="canManage('counterparties')"
          class="nav-item"
          :class="{ active: page === 'customers' }"
          @click="go('customers')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#customer"></use></svg></span><span>客户管理</span>
        </button>
        <div class="nav-label">系统管理</div>
        <button
          v-if="canManage('integrations')"
          class="nav-item"
          :class="{ active: page === 'integrations' }"
          @click="go('integrations')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#integration"></use></svg></span><span>集成与通知</span>
        </button>
        <button
          v-if="canManage('admins')"
          class="nav-item"
          :class="{ active: page === 'adminPermissions' }"
          @click="go('adminPermissions')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#admin"></use></svg></span><span>权限管理</span>
        </button>
        <button
          v-if="canManage('approval_positions')"
          class="nav-item"
          :class="{ active: page === 'approvalPositions' }"
          @click="go('approvalPositions')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#approvals"></use></svg></span><span>审批岗位</span>
        </button>
        <button
          v-if="canManage('configuration')"
          class="nav-item"
          :class="{ active: page === 'configuration' }"
          @click="go('configuration')"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#config"></use></svg></span><span>基础配置</span>
        </button>
      </template>
    </aside>
    <main class="main">
      <header class="topbar">
        <div class="crumb">
          <span class="topbar-kicker">综合项目管理系统</span><span>工作空间</span
          ><span>/</span><strong>{{ pageTitle }}</strong>
        </div>
        <div class="user-chip">
          <span>{{ authMode === "app" ? "飞书用户" : "演示身份" }}</span
          ><select
            v-if="authMode === 'mock'"
            class="identity-select"
            v-model.number="activeUserId"
            @change="switchUser"
          >
            <option v-for="item in demoUsers" :key="item.id" :value="item.id">
              {{ item.name }}
            </option></select
          ><strong v-else>{{ user.name }}</strong
          ><i>{{ user.name.slice(0, 1) }}</i
          ><button
            v-if="authMode === 'app'"
            class="text-button"
            @click="logout"
          >
            退出
          </button>
        </div>
      </header>
      <div v-if="loading" class="loading-bar"></div>
      <div class="content">
        <div v-if="errorMessage" class="notice error">
          <strong>操作失败</strong><span>{{ errorMessage }}</span
          ><button class="text-button" @click="errorMessage = ''">关闭</button>
        </div>
        <div v-if="successMessage" class="notice success">
          <strong>已完成</strong><span>{{ successMessage }}</span
          ><a
            v-if="exportReadyUrl"
            class="text-button download-fallback"
            :href="exportReadyUrl"
            download
            >点击下载 CSV</a
          ><button class="text-button" @click="successMessage = ''">
            关闭
          </button>
        </div>

        <section v-if="page === 'workbench'" class="page-view workbench-page">
          <div class="page-head">
            <div>
              <div class="eyebrow">工作台 / {{ user.name }}</div>
              <h1>{{ workbenchGreeting }}，{{ user.name }}</h1>
              <p class="muted">{{ todayLabel }}</p>
            </div>
            <a
              class="secondary workbench-travel-link"
              href="/travel.html"
              target="_blank"
              rel="noopener noreferrer"
              title="在新标签页打开"
            >
              <svg aria-hidden="true" viewBox="0 0 24 24">
                <use href="/menu-icons.svg#cost"></use>
              </svg>
              <span>差旅费标准查询</span>
            </a>
          </div>

          <section class="card worklog-calendar-card">
            <div class="section-head">
              <div>
                <h2>本月工时日历</h2>
                <p class="muted">绿色为已填报，红色为已过但未填报；点击日期可直接填报或查看。</p>
              </div>
              <div class="calendar-actions">
                <button class="secondary" @click="shiftWorklogCalendarMonth(-1)">上月</button>
                <strong>{{ worklogCalendarTitle }}</strong>
                <button class="secondary" @click="shiftWorklogCalendarMonth(1)">下月</button>
                <button class="primary" @click="openEditor(null, applicationDate())">＋ 填报工时</button>
              </div>
            </div>
            <div class="worklog-calendar-summary">
              <span>应填 {{ worklogCalendar?.summary.required_workdays || 0 }} 天</span>
              <span class="success">已填 {{ worklogCalendar?.summary.filled_days || 0 }} 天</span>
              <span class="danger">漏填 {{ worklogCalendar?.summary.missing_days || 0 }} 天</span>
              <span class="warning">审批中 {{ worklogCalendar?.summary.pending_count || 0 }} 条</span>
              <span>草稿 {{ worklogCalendar?.summary.draft_count || 0 }} 条</span>
            </div>
            <div v-if="worklogCalendarLoading" class="empty">正在加载工时日历…</div>
            <div v-else class="worklog-calendar">
              <div v-for="name in calendarWeekdays" :key="name" class="calendar-weekday">
                {{ name }}
              </div>
              <template v-for="(week, weekIndex) in worklogCalendarWeeks" :key="weekIndex">
                <button
                  v-for="(day, dayIndex) in week"
                  :key="day?.date || `${weekIndex}-${dayIndex}`"
                  class="calendar-day"
                  :class="day ? [worklogCalendarStatusClass(day.status), { today: day.is_today, rest: !day.is_workday }] : 'blank'"
                  :disabled="!day"
                  @click="day && openWorklogCalendarDay(day)"
                >
                  <template v-if="day">
                    <b>{{ day.day }}</b>
                    <span>{{ day.status_label }}</span>
                    <small v-if="day.holiday_name">{{ day.holiday_name }}</small>
                    <small v-else-if="day.quantity">{{ day.quantity }} 天</small>
                  </template>
                </button>
              </template>
            </div>
          </section>

          <template v-if="ownedProjectRows.length">
            <section class="workbench-owner-section">
              <div class="section-head">
                <div>
                  <h2>我的项目</h2>
                  <p class="muted">负责项目的预算、人工成本与收付款提醒</p>
                </div>
                <button
                  class="text-button"
                  @click="projectDataScope = 'OWNED'; go('projects')"
                >
                  进入项目管理 →
                </button>
              </div>
              <div class="workbench-owner-metrics">
                <button type="button" @click="go('projects')">
                  <b>{{ workbenchMetric("project_count") }}</b><span>负责项目</span>
                </button>
                <button type="button" @click="go('approvals')">
                  <b>{{ workbenchMetric("pending_worklog_count") }}</b
                  ><span>待审工时</span>
                </button>
                <button type="button" @click="go('projectContracts')">
                  <b>{{ moneyText(workbenchMetric("receivable_due_7d")) }}</b
              ><span>7 天内应收</span>
                </button>
                <button type="button" @click="go('projectContracts')">
                  <b>{{ moneyText(workbenchMetric("payable_due_7d")) }}</b
              ><span>7 天内应付</span>
                </button>
                <button type="button" @click="go('projectBoard')">
                  <b>{{ workbenchMetric("overdue_count") }}</b><span>逾期事项</span>
                </button>
                <button type="button" @click="go('projectBoard')">
                  <b>{{ workbenchMetric("warning_project_count") }}</b
                  ><span>预警项目</span>
                </button>
                <button type="button" @click="go('projectBoard')">
                  <b>{{ workbenchMetric("over_budget_project_count") }}</b
                  ><span>超预算项目</span>
                </button>
              </div>
              <div class="workbench-owner-grid">
                <div class="card workbench-project-card">
                  <div class="section-head">
                    <div>
                      <h2>项目经营概况</h2>
                      <p class="muted">预算、人工成本与收付款</p>
                    </div>
                  </div>
                  <div class="table-wrap">
                    <table class="workbench-project-table">
                      <thead>
                        <tr>
                          <th>项目</th>
                          <th>分类</th>
                          <th>预算执行</th>
                          <th>人员成本</th>
                          <th>已付 / 应付</th>
                          <th>已收 / 应收</th>
                          <th>预警</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr
                          v-for="item in ownedProjectRows.slice(0, 8)"
                          :key="item.id"
                          @click="openProjectDetail({ id: item.id } as Project)"
                        >
                          <td>
                            <strong>{{ item.name }}</strong>
                            <small>{{ item.code }}</small>
                          </td>
                          <td>
                            <span class="project-category-cell">{{
                              projectCategoryLabelOf(item.project_type)
                            }}</span>
                            <small>{{
                              item.project_sub_category_label ||
                              projectSubCategoryLabelOf(
                                item.project_sub_category,
                              )
                            }}</small>
                          </td>
                          <td>
                            <div class="workbench-progress">
                              <span
                                :class="projectExecutionClass(item.execution_status)"
                              >
                                {{ projectExecutionLabel(item.execution_status) }}
                              </span>
                              <small
                                >{{ item.completion_rate === null ? "未设置预算" : formatProjectDays(item.completion_rate) + "%" }} · {{ formatProjectDays(item.actual_days) }} / {{ formatProjectDays(item.budget_days) }} 天</small
                              >
                            </div>
                          </td>
                          <td>{{ moneyText(item.personnel_cost) }}</td>
                          <td>{{ moneyText(item.paid) }} / {{ moneyText(item.payable) }}</td>
                          <td>{{ moneyText(item.received) }} / {{ moneyText(item.receivable) }}</td>
                          <td>
                            <span v-if="item.warning" class="tag warning">{{ item.warning }}</span>
                            <span v-else>—</span>
                          </td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                  <div class="workbench-quick-actions">
                    <button
                      v-if="canManage('receipts')"
                      class="secondary"
                      @click="go('projectReceipts')"
                    >
                      ＋ 合同收款
                    </button>
                    <button
                      v-if="canManage('payments')"
                      class="secondary"
                      @click="go('projectPayments')"
                    >
                      ＋ 合同付款
                    </button>
                    <button class="primary" @click="go('approvals')">工时审批</button>
                  </div>
                </div>
                <section class="card workbench-reminders">
                  <div class="section-head">
                    <div>
                      <h2>项目提醒</h2>
                      <p class="muted">收付款到期与逾期事项</p>
                    </div>
                  </div>
                  <div
                    v-if="!workbenchOverview?.reminders.length"
                    class="empty"
                  >
                    近期没有收付款到期或逾期事项
                  </div>
                  <button
                    v-for="reminder in workbenchOverview?.reminders.slice(0, 6)"
                    :key="reminder.kind + reminder.stage_name + reminder.planned_date"
                    class="list-link"
                    @click="go('projectContracts')"
                  >
                    <span
                      ><strong>{{ reminder.project_name }} · {{ reminder.stage_name }}</strong
                      ><small
                        >{{ workbenchReminderLabel(reminder.kind) }} ·
                        {{ reminder.planned_date }} · 剩余
                        {{ moneyText(reminder.remaining) }}</small
                      ></span
                    ><span
                      class="tag"
                      :class="
                        reminder.kind.startsWith('OVERDUE') ? 'danger' : 'warning'
                      "
                      >{{ workbenchReminderLabel(reminder.kind) }}</span
                    >
                  </button>
                </section>
              </div>
            </section>
          </template>

          <section class="workbench-employee-section">
            <div class="section-head">
              <div>
                <h2>我的工时</h2>
                <p class="muted">本月填报与审批进度</p>
              </div>
              <button class="primary" @click="openEditor()">＋ 填报工时</button>
            </div>
            <div class="metrics workbench-employee-metrics">
              <article class="card">
                <b class="metric-value-compact">{{ approvedSummary }}</b
                ><span>本月总计工时审批数</span>
              </article>
              <article class="card">
                <b>{{
                  worklogs.filter((item) => item.status === "PENDING_APPROVAL")
                    .length
                }}</b
                ><span>我的审批中</span>
              </article>
              <article class="card">
                <b>{{ pendingApprovals.length }}</b
                ><span>待我审批</span>
              </article>
              <article class="card">
                <b>{{ draftCount }}</b
                ><span>草稿/待修改</span>
              </article>
            </div>
            <div class="two-columns">
              <section class="card">
                <div class="section-head">
                  <div>
                    <h2>待处理事项</h2>
                    <p class="muted">需要你完成的操作</p>
                  </div>
                </div>
                <button v-if="draftCount" class="list-link" @click="go('worklogs')">
                  <span
                    ><strong>处理待提交工时</strong
                    ><small>{{ draftCount }} 条草稿或驳回记录</small></span
                  ><span>→</span></button
                ><button
                  v-if="pendingApprovals.length"
                  class="list-link"
                  @click="go('approvals')"
                >
                  <span
                    ><strong>处理工时审批</strong
                    ><small>{{ pendingApprovals.length }} 条待我审批任务</small
                    ></span
                  ><span>→</span>
                </button>
                <div v-if="!draftCount && !pendingApprovals.length" class="empty">
                  当前没有待处理事项
                </div>
              </section>
              <section class="card">
                <h2>最近工时</h2>
                <button
                  v-for="item in worklogs.slice(0, 4)"
                  :key="item.id"
                  class="list-link"
                  @click="
                    ['DRAFT', 'REJECTED'].includes(item.status)
                      ? openEditor(item)
                      : openWorklog(item)
                  "
                >
                  <span
                    ><strong>{{ item.project_name_snapshot }}</strong
                    ><small
                      >{{ item.start_date }} · {{ item.description }}</small
                    ></span
                  ><span class="tag" :class="statusClass(item.status)">{{
                    statusLabel(item.status)
                  }}</span>
                </button>
              </section>
            </div>
          </section>
        </section>

        <section
          v-else-if="page === 'worklogs'"
          class="page-view worklogs-page"
        >
          <div class="page-head">
            <div>
              <div class="eyebrow">我的工时</div>
              <h1>我的工时</h1>
              <p class="muted">每条工作内容单独提交，随时查看审批进度。</p>
            </div>
            <button class="primary" @click="openEditor()">＋ 新增工时</button>
          </div>
          <section class="card worklog-list-card">
            <div class="worklog-toolbar">
              <div class="filters">
                <label class="filter-label"
                  >状态<select v-model="selectedStatus">
                    <option value="">全部状态</option>
                    <option value="DRAFT">草稿</option>
                    <option value="PENDING_APPROVAL">审批中</option>
                    <option value="REJECTED">已驳回</option>
                    <option value="APPROVED">已通过</option>
                  </select></label
                >
              </div>
              <div class="worklog-count">
                <strong>{{ filteredWorklogs.length }}</strong
                ><span>条工时记录</span
                ><span class="worklog-count-divider"></span
                ><span>已通过 {{ approvedSummary }}</span>
              </div>
              <small class="status-sync-note"
                >状态自动更新{{
                  statusSyncedAt ? ` · ${statusSyncedAt}` : ""
                }}</small
              >
            </div>
            <div class="table-wrap">
              <table class="worklog-table">
                <thead>
                  <tr>
                    <th>日期</th>
                    <th>项目与工作内容</th>
                    <th>工时</th>
                    <th>审批人</th>
                    <th>状态</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in filteredWorklogs" :key="item.id">
                    <td class="worklog-date">
                      <span>{{ item.start_date }}</span
                      ><small v-if="item.end_date !== item.start_date"
                        >至 {{ item.end_date }}</small
                      >
                    </td>
                    <td class="worklog-summary">
                      <strong>{{ item.project_name_snapshot }}</strong
                      ><span>{{ item.description }}</span>
                    </td>
                    <td class="worklog-quantity">
                      <strong>{{ item.quantity }}</strong
                      ><small>{{ unitLabel(item.unit) }}</small>
                    </td>
                    <td class="worklog-approver">
                      {{ item.approver_name_snapshot || "提交后确定" }}
                    </td>
                    <td class="worklog-status">
                      <span class="tag" :class="statusClass(item.status)">{{
                        statusLabel(item.status)
                      }}</span
                      ><small
                        v-if="item.rejection_reason"
                        class="form-helper"
                        >{{ item.rejection_reason }}</small
                      >
                    </td>
                    <td class="worklog-actions">
                      <div class="table-actions">
                        <button
                          v-if="['DRAFT', 'REJECTED'].includes(item.status)"
                          class="text-button"
                          @click="openEditor(item)"
                        >
                          {{
                            item.status === "REJECTED" ? "修改并提交" : "编辑"
                          }}</button
                        ><button
                          v-else
                          class="text-button"
                          @click="openDetail(item)"
                        >
                          查看详情
                        </button
                        ><button
                          v-if="canWithdrawWorklog(item)"
                          class="text-button danger-button"
                          @click="withdrawWorklog(item)"
                        >
                          撤回工时
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
              <div v-if="!filteredWorklogs.length" class="empty">
                当前筛选范围没有工时记录<button
                  class="primary"
                  @click="openEditor()"
                >
                  新增第一条工时
                </button>
              </div>
            </div>
          </section>
        </section>

        <section
          v-else-if="page === 'editor'"
          class="page-view narrow worklog-editor-page"
        >
          <div class="page-head">
            <div>
              <div class="eyebrow">工时填报</div>
              <h1>{{ editingId ? "修改工时" : "新增工时" }}</h1>
              <p class="muted">
                先选择工时类型；项目类工时再选择项目名称，非项目类工时只填写事项内容。
              </p>
            </div>
            <div class="actions worklog-editor-head-actions">
              <button
                v-if="!editingId"
                class="secondary worklog-reuse-button"
                :disabled="!lastCreatedWorklog"
                title="带入最近创建的一条工时内容"
                @click="reuseLastWorklog"
              >带入上次工时</button>
              <span class="tag teal">工作日天数</span>
            </div>
          </div>
          <section class="card form-card">
            <div class="mobile-worklog-summary" aria-hidden="true">
              <div>
                <small>工时类型</small
                ><strong>{{ workTypeLabel(form.work_type) || "未选择" }}</strong>
              </div>
              <div>
                <small>项目</small
                ><strong>{{
                  isProjectWorkType(form.work_type)
                    ? selectedProject
                      ? selectedProject.name
                      : "未选择项目"
                    : "非项目工时"
                }}</strong>
              </div>
              <div>
                <small>工时天数</small><strong>{{ form.quantity }} 天</strong>
              </div>
            </div>
            <div class="form-grid">
              <label
                >工时类型<select v-model="form.work_type">
                  <option value="" disabled>请选择工时类型</option>
                  <option
                    v-for="option in workTypeOptionsForEditor"
                    :key="option.value"
                    :value="option.value"
                  >
                    {{ option.label }}
                  </option>
                </select><small class="form-helper">{{
                  isProjectWorkType(form.work_type)
                    ? "项目类工时需选择项目，系统按项目负责人和项目审批人两级审批"
                    : "非项目工时不关联项目，按部门负责人审批"
                }}</small></label
              ><div
                v-if="isProjectWorkType(form.work_type)"
                class="project-picker-label"
              >
                <span class="project-picker-label-text">项目</span>
                <div class="project-picker" @click.stop @pointerdown.stop>
                  <button
                    type="button"
                    class="project-picker-trigger"
                    :aria-expanded="projectPickerOpen"
                    @click="toggleProjectPicker"
                    @keydown.esc.prevent="closeProjectPicker"
                  >
                    <span v-if="selectedProject"
                      ><strong>{{ selectedProject.name }}</strong
                      ><small
                        >{{ selectedProject.code }} ·
                        {{ projectCategoryLabelOf(selectedProject.project_type) }} ·
                        点击展开筛选项目</small
                      ></span
                    ><span v-else class="project-picker-placeholder">请选择可填报项目</span
                    ><span class="project-picker-chevron" aria-hidden="true"
                      >⌄</span
                    >
                  </button>
                  <div v-if="projectPickerOpen" class="project-picker-menu">
                    <input
                      ref="projectSearchInput"
                      v-model="projectQuery"
                      type="search"
                      placeholder="按项目名称或编码筛选"
                      aria-label="按项目名称或编码筛选"
                      @click.stop
                      @keydown.esc.prevent="closeProjectPicker"
                      @keydown.enter.prevent="chooseFirstFilteredProject"
                    />
                    <div ref="projectOptionsList" class="project-picker-options">
                      <button
                        v-for="project in filteredProjects"
                        :key="project.id"
                        type="button"
                        class="project-picker-option"
                        :class="{
                          'is-selected': project.id === Number(form.project_id),
                        }"
                        @mousedown.prevent
                        @click="chooseProject(project)"
                      >
                        <span
                          ><strong>{{ project.name }}</strong
                          ><small
                            >{{ project.code }} ·
                            {{ projectCategoryLabelOf(project.project_type) }} ·
                            剩余 {{ formatProjectDays(worklogOptionFor(project.id)?.remaining_days || 0) }} 人天</small
                          ></span
                        ><b
                          v-if="project.id === Number(form.project_id)"
                          aria-label="当前项目"
                          >✓</b
                        >
                      </button>
                      <p
                        v-if="worklogProjectOptionsLoading"
                        class="project-picker-empty"
                      >
                        正在加载你的项目…
                      </p>
                      <p
                        v-else-if="!filteredProjects.length"
                        class="project-picker-empty"
                      >
                        没有匹配的可填报项目
                      </p>
                    </div>
                  </div>
                </div>
                <small
                  class="form-helper"
                  :class="
                    isSelfApprover && selectedProject?.leader_user_id
                      ? 'muted'
                      : ''
                  "
                  >实际审批人：{{ actualApproverName }}</small
                >
              </div>
              <div
                v-if="isProjectWorkType(form.work_type) && selectedWorklogProjectOption"
                class="worklog-budget-status full"
                :class="{
                  warning: selectedWorklogProjectOption.status === 'NEAR_BUDGET' || worklogExpectedRemaining === 0,
                  danger: selectedWorklogProjectOption.status === 'NOT_CONFIGURED' || Number(worklogExpectedRemaining) < 0,
                }"
              >
                <div><span>项目人天预算</span><strong>{{ formatProjectDays(selectedWorklogProjectOption.budget_days) }} 人天</strong></div>
                <div><span>已占用</span><strong>{{ formatProjectDays(selectedWorklogProjectOption.occupied_days) }} 人天</strong></div>
                <div><span>当前剩余</span><strong>{{ formatProjectDays(selectedWorklogProjectOption.remaining_days) }} 人天</strong></div>
                <div><span>本次提交后</span><strong>{{ formatProjectDays(Number(worklogExpectedRemaining)) }} 人天</strong></div>
                <p v-if="selectedWorklogProjectOption.budget_days <= 0">请联系项目负责人设置项目人天预算；当前仍可保存草稿。</p>
                <p v-else-if="Number(worklogExpectedRemaining) < 0">本次填报超出剩余预算 {{ formatProjectDays(Math.abs(Number(worklogExpectedRemaining))) }} 人天；当前仍可保存草稿。</p>
                <p v-else-if="worklogExpectedRemaining === 0">提交后项目人天预算将刚好用完。</p>
              </div>
              <div v-if="isSelfApprover" class="notice warning full">
                <strong>本人填报</strong
                ><span>本人是项目审批人，本条工时将由上级领导审批。</span>
              </div>
              <label v-if="isProjectWorkType(form.work_type)"
                >项目阶段<select v-model="form.stage">
                  <option value="" disabled>请选择项目阶段</option>
                  <option
                    v-for="option in activeConfigOptions('project_stage')"
                    :key="option.value"
                    :value="option.value"
                  >
                    {{ option.label }}
                  </option>
                </select></label
              ><label
                >工作状态<select v-model="form.work_status">
                  <option value="" disabled>请选择工作状态</option>
                  <option
                    v-for="option in activeConfigOptions('work_status')"
                    :key="option.value"
                    :value="option.value"
                  >
                    {{ option.label }}
                  </option>
                </select></label
              ><label
                >填报日期<input v-model="form.fill_date" type="date" /></label
              ><label
                >开始日期<input v-model="form.start_date" type="date" /></label
              ><label
                >结束日期<input v-model="form.end_date" type="date" /></label
              ><label
                >工时天数<input
                  v-model.number="form.quantity"
                  type="number"
                  min="1"
                  step="1"
                  readonly /><small class="form-helper">按开始日期和结束日期自动计算（国家法定工作日，含调休）</small></label
              ><label class="full"
                >工作描述<textarea
                  v-model="form.description"
                  placeholder="描述本次工作的具体产出，至少 2 个字"
                ></textarea>
              </label>
            </div>
            <div class="form-footer">
              <button class="secondary" @click="go('worklogs')">取消</button
              ><button class="secondary" @click="saveWorklog(false)">
                保存草稿</button
              ><button class="primary" :disabled="worklogBudgetSubmitBlocked" @click="saveWorklog(true)">
                保存并提交
              </button>
            </div>
          </section>
        </section>

        <section
          v-else-if="page === 'detail'"
          class="page-view worklog-detail-page"
        >
          <div class="page-head detail-page-head">
            <div>
              <div class="eyebrow">工时详情</div>
              <h1>工时提交结果</h1>
              <p class="muted">本条工时的完整信息、审批状态和通知结果。</p>
            </div>
            <div class="actions detail-page-actions">
              <button
                v-if="canWithdrawSelectedWorklog"
                class="secondary danger-button"
                @click="withdrawWorklog()"
              >
                撤回工时
              </button>
              <button class="secondary" @click="go('worklogs')">
                返回我的工时
              </button>
            </div>
          </div>
          <section v-if="selectedTask" class="detail-layout">
            <article class="card detail-main-card">
              <div class="detail-result-head">
                <div class="detail-serial">
                  <small>工时单号</small
                  ><strong>{{ selectedTask.serial_no }}</strong>
                </div>
                <div class="detail-result-status">
                  <small>当前状态</small
                  ><span
                    class="tag"
                    :class="statusClass(selectedTask.worklog.status)"
                    >{{ statusLabel(selectedTask.worklog.status) }}</span
                  >
                </div>
                <div class="detail-approver">
                  <small>实际审批人</small
                  ><strong>{{
                    selectedTask.worklog.approver_name_snapshot || "未确定"
                  }}</strong>
                </div>
              </div>
              <div class="detail-section">
                <div class="detail-section-head">
                  <div>
                    <small class="detail-kicker">工作摘要</small>
                    <h2>工作信息</h2>
                  </div>
                  <span class="tag teal"
                    >{{ selectedTask.worklog.quantity }} 天</span
                  >
                </div>
                <div class="detail-grid">
                  <div>
                    <small>项目</small
                    ><strong>{{
                      selectedTask.worklog.project_name_snapshot
                    }}</strong>
                  </div>
                  <div>
                    <small>项目阶段</small
                    ><strong>{{ selectedTask.worklog.stage }}</strong>
                  </div>
                  <div>
                    <small>工时类型</small
                    ><strong>{{
                      workTypeLabel(selectedTask.worklog.work_type)
                    }}</strong>
                  </div>
                  <div>
                    <small>工作状态</small
                    ><strong>{{
                      workStatusLabel(selectedTask.worklog.work_status)
                    }}</strong>
                  </div>
                  <div>
                    <small>填报日期</small
                    ><strong>{{ selectedTask.worklog.fill_date || selectedTask.worklog.start_date }}</strong>
                  </div>
                  <div>
                    <small>日期范围</small
                    ><strong
                      >{{ selectedTask.worklog.start_date }} 至
                      {{ selectedTask.worklog.end_date }}</strong
                    >
                  </div>
                  <div>
                    <small>提交时间</small
                    ><strong class="date-value">{{
                      formatDateTime(selectedTask.worklog.submitted_at) ||
                      "尚未提交"
                    }}</strong>
                  </div>
                  <div>
                    <small>处理时间</small
                    ><strong class="date-value">{{
                      formatDateTime(selectedTask.processed_at) ||
                      "待审批人处理"
                    }}</strong>
                  </div>
                  <div
                    v-if="
                      selectedTask.worklog.approval_comment ||
                      selectedTask.comment
                    "
                  >
                    <small>审批意见</small
                    ><strong>{{
                      selectedTask.worklog.approval_comment ||
                      selectedTask.comment
                    }}</strong>
                  </div>
                </div>
                <div class="detail-description">
                  <small>工作描述</small>
                  <p>{{ selectedTask.worklog.description }}</p>
                </div>
                <div
                  v-if="selectedTask.worklog.rejection_reason"
                  class="detail-description rejection-copy"
                >
                  <small>驳回原因</small>
                  <p>{{ selectedTask.worklog.rejection_reason }}</p>
                </div>
              </div>
              <div
                class="notice detail-notice"
                :class="
                  selectedTask.notification?.status === 'SENT' ? '' : 'warning'
                "
              >
                <strong
                  >飞书通知：{{
                    notificationStatusLabel(selectedTask.notification?.status)
                  }}</strong
                ><span v-if="selectedTask.notification?.status === 'SENT'"
                  >审批人可从飞书消息进入系统处理。</span
                ><span v-else>{{
                  notificationErrorLabel(
                    selectedTask.notification?.error_message,
                  )
                }}</span>
              </div>
            </article>
            <aside class="card detail-timeline-card">
              <div class="detail-section-head">
                <div>
                  <small class="detail-kicker">审批流程</small>
                  <h2>审批时间线</h2>
                </div>
                <span
                  class="tag"
                  :class="statusClass(selectedTask.worklog.status)"
                  >{{
                    selectedTask.status === "PENDING"
                      ? "待处理"
                      : statusLabel(selectedTask.status)
                  }}</span
                >
              </div>
              <div class="timeline">
                <div>
                  <b>提交工时</b
                  ><small
                    >{{ formatDateTime(selectedTask.submitted_at) }} ·
                    {{ userName(selectedTask.submitter_user_id) }}</small
                  >
                </div>
                <div>
                  <b>确定审批人</b
                  ><small>{{
                    selectedTask.worklog.approver_name_snapshot || "未确定"
                  }}</small>
                </div>
                <div>
                  <b>发送飞书通知</b
                  ><small>{{
                    notificationStatusLabel(selectedTask.notification?.status)
                  }}</small
                  ><small
                    v-if="selectedTask.notification?.status === 'FAILED'"
                    >{{
                      notificationErrorLabel(
                        selectedTask.notification.error_message,
                      )
                    }}</small
                  >
                </div>
                <div>
                  <b>{{
                    selectedTask.status === "PENDING"
                      ? "等待处理"
                      : selectedTask.status === "APPROVED"
                        ? "审批通过"
                        : selectedTask.status === "WITHDRAWN"
                          ? "已撤回"
                          : "已驳回"
                  }}</b
                  ><small>{{
                    formatDateTime(selectedTask.processed_at) || "待审批人处理"
                  }}</small
                  ><small v-if="selectedTask.comment"
                    >审批意见：{{ selectedTask.comment }}</small
                  >
                </div>
              </div>
              <button
                v-if="canWithdrawSelectedWorklog"
                class="secondary danger-button detail-back-button"
                @click="withdrawWorklog()"
              >
                撤回工时
              </button>
              <button
                class="secondary detail-back-button"
                @click="go('worklogs')"
              >
                返回我的工时
              </button>
            </aside>
          </section>
          <section v-else class="card empty">
            <h2>还没有可查看的工时提交</h2>
            <button class="primary" @click="go('worklogs')">
              返回我的工时
            </button>
          </section>
        </section>

        <section
          v-else-if="page === 'approvals'"
          class="page-view approval-page"
        >
          <div class="page-head">
            <div>
              <div class="eyebrow">工时审批</div>
              <h1>工时审批</h1>
              <p class="muted">按待处理和历史结果查看你负责的工时审批。</p>
            </div>
            <button class="secondary" @click="refresh">刷新</button>
          </div>
          <section class="card approval-card">
            <div class="approval-tabs" role="tablist" aria-label="工时审批状态">
              <button
                class="approval-tab"
                :class="{ active: approvalTab === 'pending' }"
                role="tab"
                :aria-selected="approvalTab === 'pending'"
                @click="approvalTab = 'pending'"
              >
                <span>待我审批</span
                ><b v-if="pendingApprovals.length">{{
                  pendingApprovals.length
                }}</b></button
              ><button
                class="approval-tab"
                :class="{ active: approvalTab === 'processed' }"
                role="tab"
                :aria-selected="approvalTab === 'processed'"
                @click="approvalTab = 'processed'"
              >
                <span>已审批</span
                ><b v-if="processedApprovals.length">{{
                  processedApprovals.length
                }}</b>
              </button>
            </div>
            <div
              v-if="approvalTab === 'pending' && pendingApprovals.length"
              class="approval-batch-bar"
            >
              <label class="batch-check">
                <input
                  type="checkbox"
                  :checked="allPendingApprovalSelected"
                  @change="toggleAllPendingApprovals"
                />
                全选
              </label>
              <span>已选择 {{ selectedApprovalTasks.length }} 条</span>
              <button
                class="primary success-button"
                :disabled="!selectedApprovalTasks.length || batchApprovalBusy"
                @click="batchProcessApprovals('approve')"
              >
                批量通过
              </button>
              <button
                class="secondary danger-button"
                :disabled="!selectedApprovalTasks.length || batchApprovalBusy"
                @click="batchProcessApprovals('reject')"
              >
                批量驳回
              </button>
              <button
                class="text-button"
                :disabled="!selectedApprovalTasks.length"
                @click="selectedApprovalIds = []"
              >
                清空选择
              </button>
            </div>
            <div v-if="approvalItems.length" class="approval-list">
              <button
                v-for="task in approvalItems"
                :key="task.id"
                class="approval-row"
                @click="openTask(task)"
              >
                <input
                  v-if="approvalTab === 'pending'"
                  v-model="selectedApprovalIds"
                  class="approval-row-check"
                  type="checkbox"
                  :value="task.id"
                  @click.stop
                  @change.stop
                />
                <span
                  ><strong>{{ task.worklog.project_name_snapshot }}</strong
                  ><small
                    >{{ userName(task.submitter_user_id) }} ·
                    填报 {{ task.worklog.fill_date || task.worklog.start_date }} ·
                    {{ task.worklog.quantity }} 天</small
                  ><small>{{ task.worklog.description }}</small></span
                ><span
                  ><span
                    class="tag"
                    :class="
                      approvalTab === 'pending'
                        ? 'warning'
                        : statusClass(task.status)
                    "
                    >{{
                      approvalTab === "pending"
                        ? "待处理"
                        : statusLabel(task.status)
                    }}</span
                  ><b>→</b></span
                >
              </button>
            </div>
            <div v-else class="empty">
              <h2>
                {{
                  approvalTab === "pending" ? "暂无待审批" : "暂无已审批记录"
                }}
              </h2>
              <p>
                {{
                  approvalTab === "pending"
                    ? "新的工时提交后会出现在这里。"
                    : "处理过的工时审批会保留在这里。"
                }}
              </p>
            </div>
          </section>
        </section>

        <section v-else-if="page === 'approvalDetail'" class="page-view narrow">
          <div class="page-head">
            <div>
              <div class="eyebrow">
                审批详情 / {{ selectedTask?.serial_no }}
              </div>
              <h1>工时审批详情</h1>
              <p class="muted">
                提交人：{{
                  userName(selectedTask?.submitter_user_id || null)
                }}
                · {{ selectedTask?.submitted_at }}
              </p>
            </div>
            <span
              v-if="selectedTask"
              class="tag"
              :class="
                statusClass(
                  selectedTask.status === 'PENDING'
                    ? 'PENDING_APPROVAL'
                    : selectedTask.status,
                )
              "
              >{{
                selectedTask.status === "PENDING"
                  ? "待审批"
                  : statusLabel(selectedTask.status)
              }}</span
            >
          </div>
          <section v-if="selectedTask" class="two-columns">
            <section class="card">
              <h2>工作内容</h2>
              <div class="detail-grid">
                <div>
                  <small>项目</small
                  ><strong>{{
                    selectedTask.worklog.project_name_snapshot
                  }}</strong>
                </div>
                <div>
                  <small>项目阶段</small
                  ><strong>{{ selectedTask.worklog.stage }}</strong>
                </div>
                <div>
                  <small>工时类型</small
                  ><strong>{{
                    workTypeLabel(selectedTask.worklog.work_type)
                  }}</strong>
                </div>
                <div>
                  <small>工作状态</small
                  ><strong>{{
                    workStatusLabel(selectedTask.worklog.work_status)
                  }}</strong>
                </div>
                <div>
                  <small>填报日期</small
                  ><strong>{{ selectedTask.worklog.fill_date || selectedTask.worklog.start_date }}</strong>
                </div>
                <div>
                  <small>日期范围</small
                  ><strong
                    >{{ selectedTask.worklog.start_date }} 至
                    {{ selectedTask.worklog.end_date }}</strong
                  >
                </div>
                <div>
                  <small>工时天数</small
                  ><strong>{{ selectedTask.worklog.quantity }} 天</strong>
                </div>
                <div>
                  <small>审批人</small
                  ><strong>{{
                    selectedTask.worklog.approver_name_snapshot
                  }}</strong>
                </div>
                <div class="full">
                  <small>工作描述</small
                  ><strong>{{ selectedTask.worklog.description }}</strong>
                </div>
              </div>
              <div
                v-if="
                  selectedTask.status === 'PENDING' &&
                  selectedTask.approver_user_id === activeUserId
                "
                class="actions"
              >
                <button
                  class="primary success-button"
                  @click="processTask('approve')"
                >
                  通过</button
                ><button
                  class="secondary danger-button"
                  @click="processTask('reject')"
                >
                  驳回</button
                ><button class="secondary" @click="remindTask">
                  重新发送通知
                </button>
              </div>
              <div
                v-if="
                  selectedTask.status === 'PENDING' &&
                  selectedTask.approver_user_id === activeUserId
                "
                class="reject-box"
              >
                <label
                  >驳回原因（驳回时必填）<textarea
                    v-model="rejectionReason"
                    placeholder="请填写需要修改的内容"
                  ></textarea>
                </label>
              </div>
              <div
                v-if="selectedTask.status === 'REJECTED'"
                class="notice error"
              >
                <strong>驳回意见</strong><span>{{ selectedTask.comment }}</span>
              </div>
            </section>
            <section class="card">
              <h2>审批时间线</h2>
              <div class="timeline">
                <div>
                  <b>提交工时</b
                  ><small
                    >{{ selectedTask.submitted_at }} ·
                    {{ userName(selectedTask.submitter_user_id) }}</small
                  >
                </div>
                <div>
                  <b>发送飞书通知</b
                  ><small>{{
                    notificationStatusLabel(selectedTask.notification?.status)
                  }}</small
                  ><small
                    v-if="selectedTask.notification?.status === 'FAILED'"
                    >{{
                      notificationErrorLabel(
                        selectedTask.notification.error_message,
                      )
                    }}</small
                  >
                </div>
                <div>
                  <b>{{
                    selectedTask.status === "PENDING"
                      ? "等待处理"
                      : selectedTask.status === "APPROVED"
                        ? "审批通过"
                        : "已驳回"
                  }}</b
                  ><small>{{
                    selectedTask.processed_at || "待审批人处理"
                  }}</small
                  ><small v-if="selectedTask.comment"
                    >审批意见：{{ selectedTask.comment }}</small
                  >
                </div>
              </div>
            </section>
          </section>
          <section v-else class="card empty">
            <h2>审批任务不存在</h2>
            <button class="primary" @click="go('approvals')">
              返回待我审批
            </button>
          </section>
        </section>

        <section v-else-if="page === 'reports'" class="page-view report-page">
          <div class="page-head report-page-head">
            <div>
              <div class="eyebrow">工时看板</div>
              <h1>工时看板</h1>
              <p class="muted">
                只看工时口径：工时类型、项目/非项目结构和项目阶段占比。
              </p>
            </div>
            <span class="tag teal">{{
              report?.scope.department_name || "全部部门"
            }}</span>
          </div>
          <section class="card report-toolbar">
            <div class="report-toolbar-head">
              <div>
                <span class="report-toolbar-kicker">视图筛选</span
                ><strong>筛选看板数据</strong>
              </div>
              <span class="report-toolbar-meta">数据口径：已通过、已锁定</span>
            </div>
            <div class="report-filter">
              <label
                >部门<select v-model="reportDepartment">
                  <option value="">全部部门</option>
                  <option
                    v-for="name in report?.scope.department_options || []"
                    :key="name"
                    :value="name"
                  >
                    {{ name }}
                  </option>
                </select></label
              ><label
                >人员<select v-model.number="reportUserId">
                  <option :value="0">全部人员</option>
                  <option v-for="person in demoUsers" :key="person.id" :value="person.id">
                    {{ person.name }} · {{ person.department_name || "未同步部门" }}
                  </option>
                </select></label
              ><label
                >项目<select v-model.number="reportProjectId">
                  <option :value="0">全部项目</option>
                  <option v-for="item in reportProjectOptions" :key="item.id" :value="item.id">
                    {{ item.name }}
                  </option>
                </select></label
              ><label
                >工时类型<select v-model="reportWorkType">
                  <option value="">全部类型</option>
                  <option
                    v-for="option in reportWorkTypeOptions"
                    :key="option.value"
                    :value="option.value"
                  >
                    {{ option.label }}
                  </option>
                </select></label
              ><label
                >审批状态<select v-model="reportStatus">
                  <option value="">全部状态</option>
                  <option
                    v-for="option in reportStatusOptions"
                    :key="option.value"
                    :value="option.value"
                  >
                    {{ option.label }}
                  </option>
                </select></label
              ><label
                >开始日期<input
                  v-model="reportPeriodStart"
                  type="date" /></label
              ><label
                >结束日期<input v-model="reportPeriodEnd" type="date"
              /></label>
            </div>
            <div class="report-toolbar-actions">
              <div class="report-toolbar-buttons">
                <button class="primary" @click="loadReport">查询</button
                ><button class="secondary" @click="exportReport">
                  导出明细
                </button>
              </div>
              <span class="report-generated-at"
                >更新于
                {{
                  report?.generated_at
                    ? formatDateTime(report.generated_at)
                    : "待查询"
                }}</span
              >
            </div>
          </section>
          <div v-if="report" class="report-overview">
            <article class="report-overview-card report-overview-primary">
              <span>已审批工时</span><strong>{{ reportTotalSummary }}</strong
              ><small>已通过和已锁定的有效工时</small>
              <div class="report-overview-foot">
                <span
                  >{{ report?.metrics.approved_count || 0 }} 条已完成审批</span
                ><span
                  >共 {{ report?.metrics.submitted_count || 0 }} 条提交</span
                >
              </div>
            </article>
            <article class="report-overview-card">
              <span>涉及项目数</span
              ><strong>{{ report?.metrics.project_count || 0 }}</strong
              ><small>当前范围有有效工时的项目</small>
              <div class="report-overview-foot">
                <span>执行中 {{ report?.metrics.execution_project_count || 0 }} 个</span>
              </div>
            </article>
            <article class="report-overview-card">
              <span>待审批记录</span
              ><strong>{{ report?.metrics.pending_count || 0 }}</strong
              ><small
                >其中 {{ report?.metrics.overdue_pending_count || 0 }} 条超过 1
                天</small
              >
              <div class="report-overview-foot">
                <span
                  >审批完成率 {{ report?.metrics.approval_rate || 0 }}%</span
                >
              </div>
            </article>
            <article class="report-overview-card report-overview-rate">
              <span>填报完成率</span
              ><strong>{{ report?.metrics.fill_completion_rate || 0 }}%</strong
              ><small
                >已填 {{ report?.metrics.filled_user_days || 0 }} /
                应填 {{ report?.metrics.required_user_days || 0 }} 个工作日人次</small
              >
              <div class="report-overview-foot">
                <span>漏填 {{ report?.metrics.missing_user_days || 0 }} 个</span
                ><span>人员 {{ report?.metrics.active_user_count || 0 }} 人</span>
              </div>
            </article>
            <article class="report-overview-card report-overview-people">
              <span>填报人数</span
              ><strong>{{ report?.metrics.user_count || 0 }}</strong
              ><small>当前范围有有效工时</small>
              <div class="report-overview-foot">
                <span>覆盖当前筛选部门</span>
              </div>
            </article>
            <article class="report-overview-card report-overview-rate">
              <span>审批通过率</span
              ><strong>{{ report?.metrics.approval_rate || 0 }}%</strong
              ><small>已通过记录 / 已提交记录</small>
              <div class="report-overview-foot">
                <span>已完成 {{ report?.metrics.approved_count || 0 }} 条</span>
              </div>
            </article>
          </div>
          <div v-if="report" class="report-chart-grid report-echarts-grid worklog-dashboard-v2">
            <section class="card report-card report-feature-card">
              <div class="section-head">
                <div>
                  <h2>工时类型分布</h2>
                  <p class="muted">固定展示新版工时类型，历史类型兼容展示不重复。</p>
                </div>
                <strong>天</strong>
              </div>
              <div ref="workTypeChartEl" class="report-chart"></div>
            </section>
            <section class="card report-card report-feature-card">
              <div class="section-head">
                <div>
                  <h2>项目类 / 非项目类</h2>
                  <p class="muted">研发项目和技术服务为项目类，其余为非项目类。</p>
                </div>
                <strong>占比</strong>
              </div>
              <div ref="projectKindChartEl" class="report-chart"></div>
            </section>
            <section class="card report-card">
              <div class="section-head">
                <div>
                  <h2>项目工时阶段占比</h2>
                  <p class="muted">只统计研发项目工时和技术服务工时。</p>
                </div>
                <strong>项目类</strong>
              </div>
              <div ref="projectStageShareChartEl" class="report-chart"></div>
            </section>
            <section class="card report-card">
              <div class="section-head">
                <div>
                  <h2>各项目阶段占比</h2>
                  <p class="muted">按项目拆分阶段投入比例，快速看每个项目投入集中在哪些阶段。</p>
                </div>
                <strong>Top 10</strong>
              </div>
              <div ref="projectStageChartEl" class="report-chart"></div>
            </section>
            <section class="card report-card">
              <div class="section-head">
                <div>
                  <h2>部门投入排行</h2>
                  <p class="muted">按部门汇总全部已审批工时，包含非项目工时。</p>
                </div>
                <strong>天</strong>
              </div>
              <div ref="departmentChartEl" class="report-chart"></div>
            </section>
            <section class="card report-card">
              <div class="section-head">
                <div>
                  <h2>人员工时排行</h2>
                  <p class="muted">按填报人汇总全部已审批工时。</p>
                </div>
                <strong>前 8 名</strong>
              </div>
              <div ref="userChartEl" class="report-chart"></div>
            </section>
          </div>
          <section v-else class="card empty">报表正在加载，请稍候</section>
        </section>

        <section
          v-else-if="page === 'projects'"
          class="page-view project-management-page project-v3-page"
        >
          <div class="page-head">
            <div>
              <div class="eyebrow">项目主数据</div>
              <h1>项目管理</h1>
              <p class="muted">
                维护项目主信息。预算执行、人工成本和经营数据在项目详情中查看。
              </p>
            </div>
            <div class="actions">
              <button class="primary" @click="openProjectForm">
                ＋ 新增项目
              </button>
            </div>
          </div>
          <section class="card project-filter-card project-v3-filter-card">
            <div class="project-filter-heading">
              <strong>筛选项目</strong>
              <div class="scope-switch" aria-label="项目数据范围">
                <button
                  type="button"
                  :class="{ active: projectDataScope === 'OWNED' }"
                  @click="
                    projectDataScope = 'OWNED';
                    queryProjects();
                  "
                >
                  我负责的
                </button>
                <button
                  type="button"
                  :class="{ active: projectDataScope === 'ALL' }"
                  @click="
                    projectDataScope = 'ALL';
                    queryProjects();
                  "
                >
                  全部项目
                </button>
              </div>
            </div>
            <div class="project-filter-grid">
              <label
                >项目大类<select v-model="projectFilterType">
                  <option value="">全部大类</option>
                  <option
                    v-for="option in projectCategoryOptions"
                    :key="option.value"
                    :value="option.value"
                  >
                    {{ option.label }}
                  </option>
                </select></label
              ><label
                >项目小类<select
                  v-model="projectFilterSubCategory"
                  :disabled="!projectFilterType"
                >
                  <option value="">
                    {{ projectFilterType ? "全部小类" : "请先选择大类" }}
                  </option>
                  <option
                    v-for="option in projectSubCategoryOptions(
                      projectFilterType,
                    )"
                    :key="option.value"
                    :value="option.value"
                  >
                    {{ option.label }}
                  </option>
                </select></label
              ><label class="project-department-filter"
                >项目部门
                <div
                  class="project-department-picker"
                  :class="{ open: projectDepartmentPickerOpen }"
                >
                  <button
                    type="button"
                    class="project-department-trigger"
                    :aria-expanded="projectDepartmentPickerOpen"
                    @click="toggleProjectDepartmentPicker"
                    @keydown.esc="projectDepartmentPickerOpen = false"
                  >
                    <span :class="{ placeholder: !projectFilterDepartment }">{{
                      selectedProjectDepartmentLabel
                    }}</span
                    ><span class="project-department-chevron">⌄</span>
                  </button>
                  <div
                    v-if="projectDepartmentPickerOpen"
                    class="project-department-menu"
                    role="listbox"
                    @keydown.esc="projectDepartmentPickerOpen = false"
                  >
                    <button
                      type="button"
                      class="project-department-option project-department-all"
                      :class="{ selected: !projectFilterDepartment }"
                      @click="selectProjectDepartment(0)"
                    >
                      <span>全部部门</span
                      ><b v-if="!projectFilterDepartment">✓</b>
                    </button>
                    <div
                      v-for="node in projectDepartmentTree"
                      :key="node.department.id"
                      class="project-department-row"
                      :style="{ '--tree-depth': node.depth }"
                    >
                      <button
                        type="button"
                        class="project-department-expand"
                        :class="{ 'is-leaf': !node.hasChildren }"
                        :aria-label="
                          node.hasChildren ? '展开或收起下级部门' : '无下级部门'
                        "
                        @click.stop="
                          node.hasChildren &&
                          toggleProjectDepartmentNode(node.department.id)
                        "
                      >
                        <span v-if="node.hasChildren">{{
                          projectDepartmentExpanded.has(node.department.id)
                            ? "−"
                            : "+"
                        }}</span></button
                      ><button
                        type="button"
                        class="project-department-option"
                        :class="{
                          selected:
                            projectFilterDepartment === node.department.id,
                        }"
                        @click="selectProjectDepartment(node.department.id)"
                      >
                        <span>{{ node.department.name }}</span
                        ><small v-if="node.depth === 0 && node.hasChildren"
                          >包含下级部门</small
                        ><b
                          v-if="projectFilterDepartment === node.department.id"
                          >✓</b
                        >
                      </button>
                    </div>
                  </div>
                </div></label
              ><label
                >项目状态<select v-model="projectFilterStatus">
                  <option value="">全部状态</option>
                  <option
                    v-for="option in activeConfigOptions('project_status')"
                    :key="option.value"
                    :value="option.value"
                  >
                    {{ option.label }}
                  </option>
                </select></label
              ><label
                >项目负责人<select v-model.number="projectFilterOwner">
                  <option :value="0">全部负责人</option>
                  <option
                    v-for="person in projectOwnerOptions"
                    :key="person.id"
                    :value="person.id"
                  >
                    {{ person.name }} · {{ person.department_name }}
                  </option>
                </select></label
              ><label
                >客户<select v-model.number="projectFilterCustomer">
                  <option :value="0">全部客户</option>
                  <option
                    v-for="customer in customers"
                    :key="customer.id"
                    :value="customer.id"
                  >
                    {{ customer.name }}
                  </option>
                </select></label
              ><label class="project-filter-keyword"
                >项目标题<input
                  v-model.trim="projectFilterKeyword"
                  type="search"
                  placeholder="按名称或编号查询"
                  @keyup.enter="queryProjects"
              /></label>
              <div class="project-filter-actions">
                <button class="primary" @click="queryProjects">查询</button>
                <button
                  class="secondary project-filter-reset"
                  @click="resetProjectFilters"
                >
                  重置
                </button>
              </div>
            </div>
          </section>
          <section class="card project-v3-list-card">
            <div class="section-head">
              <div>
                <h2>项目列表</h2>
                <p class="muted">
                  共
                  {{ projectListTotal }} 个项目，点击项目名称查看预算与经营概况
                </p>
              </div>
              <span class="tag teal">主数据</span>
            </div>
            <div v-if="projectListLoading" class="empty">正在加载项目…</div>
            <div v-else class="table-wrap">
              <table class="project-table project-v3-table">
                <thead>
                  <tr>
                    <th>项目</th>
                    <th>状态</th>
                    <th>类型</th>
                    <th>负责人</th>
                    <th>项目人员</th>
                    <th>所属部门</th>
                    <th>客户</th>
                    <th>工时填报</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="project in projectManagementPagedProjects"
                    :key="project.id"
                    @click="openProjectDetail(project)"
                  >
                    <td>
                      <button class="project-name-link" type="button">
                        <strong>{{ project.name }}</strong>
                        <small>{{ project.code }}</small>
                      </button>
                    </td>
                    <td>
                      <span
                        class="tag"
                        :class="statusClass(project.status)"
                        >{{
                          optionLabel("project_status", project.status)
                        }}</span
                      >
                    </td>
                    <td>
                      <span class="tag teal">{{
                        projectCategoryLabelOf(project.project_type)
                      }}</span>
                      <small class="project-sub-category">{{
                        project.project_sub_category_label ||
                        projectSubCategoryLabelOf(project.project_sub_category)
                      }}</small>
                    </td>
                    <td>
                      <strong>{{ project.owner_name }}</strong>
                    </td>
                    <td>{{ project.project_member_count || 0 }} 人</td>
                    <td>
                      <span class="project-path">{{
                        project.department_path ||
                        project.department_name ||
                        "未配置"
                      }}</span>
                    </td>
                    <td>{{ project.customer_name || "未关联" }}</td>
                    <td>
                      <span
                        class="tag"
                        :class="project.allow_worklog ? 'teal' : 'neutral'"
                        >{{
                          project.allow_worklog ? "可填报" : "不可填报"
                        }}</span
                      >
                    </td>
                    <td>
                      <div class="table-actions" @click.stop>
                        <button
                          class="text-button"
                          @click="openProjectDetail(project)"
                        >
                          查看
                        </button>
                        <button
                          v-if="canAction('projects', 'EDIT')"
                          class="text-button"
                          aria-label="管理项目人员"
                          title="管理项目人员"
                          @click="openProjectMembersModal(project)"
                        >
                          人员
                        </button>
                        <button
                          v-if="canAction('projects', 'EDIT')"
                          class="text-button"
                          @click="editProject(project)"
                        >
                          编辑</button
                        ><div class="row-action-more">
                          <button
                            class="text-button row-action-trigger"
                            :aria-expanded="projectActionMenuId === project.id"
                            type="button"
                            @click="toggleProjectActionMenu(project.id)"
                          >
                            更多
                          </button>
                          <div
                            v-if="projectActionMenuId === project.id"
                            class="row-action-menu"
                          >
                            <button
                              v-if="canAction('projects', 'EDIT')"
                              class="text-button"
                              @click="runProjectRowAction(() => openProjectBudgetModal(project))"
                            >
                              预算项</button
                            ><button
                              v-if="project.status === 'PRE_APPROVAL' && canAction('projects', 'EDIT')"
                              class="text-button"
                              @click="runProjectRowAction(() => failPreApprovalProject(project))"
                            >
                              终止预立项</button
                            ><button
                              v-if="['PRE_APPROVAL', 'PRE_APPROVAL_FAILED'].includes(project.status) && canAction('projects', 'EDIT') && canAction('worklogs', 'EDIT')"
                              class="text-button"
                              @click="runProjectRowAction(() => convertProjectWorklogsToManagement(project))"
                            >
                              转管理工时</button
                            ><button
                              v-if="canAction('projects', 'DELETE')"
                              class="text-button danger-button"
                              @click="runProjectRowAction(() => deleteProject(project))"
                            >
                              删除
                            </button>
                          </div>
                        </div>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
              <div
                v-if="!projectManagementFilteredProjects.length"
                class="empty"
              >
                暂无符合当前条件的项目
              </div>
              <div class="admin-pagination project-pagination">
                <span
                  >第 {{ projectPage }} / {{ projectPageCount }} 页 · 共
                  {{ projectListTotal }} 个项目</span
                >
                <div class="admin-pagination-actions">
                  <label
                    >每页条数<select
                      v-model="projectPageSizeMode"
                      @change="changeProjectPageSizeMode"
                    >
                      <option value="10">10 条</option>
                      <option value="20">20 条</option>
                      <option value="50">50 条</option>
                      <option value="custom">自定义</option></select
                    ><input
                      v-if="projectPageSizeMode === 'custom'"
                      v-model.number="projectPageSize"
                      type="number"
                      min="1"
                      max="200"
                      placeholder="1-200"
                      @change="changeProjectCustomPageSize" /></label
                  ><button
                    class="secondary"
                    :disabled="projectPage <= 1"
                    @click="changeProjectPage(projectPage - 1)"
                  >
                    上一页</button
                  ><button
                    class="secondary"
                    :disabled="projectPage >= projectPageCount"
                    @click="changeProjectPage(projectPage + 1)"
                  >
                    下一页
                  </button>
                </div>
              </div>
            </div>
          </section>
          <div v-if="projectFormOpen" class="modal-backdrop">
            <section
              class="modal-card"
              role="dialog"
              aria-modal="true"
              aria-labelledby="project-modal-title"
            >
              <div class="modal-head">
                <div>
                  <div class="eyebrow">项目表单</div>
                  <h2 id="project-modal-title">
                    {{ editingProjectId ? "编辑项目" : "新增项目" }}
                  </h2>
                  <p class="muted">
                    负责人、项目部门、审批人和上级领导必须选择组织架构中的启用项。
                  </p>
                </div>
                <button
                  class="modal-close"
                  aria-label="关闭弹窗"
                  @click="resetProjectForm"
                >
                  ×
                </button>
              </div>
              <div class="form-grid project-v3-form-grid">
                <label
                  >项目编码（可选）<input
                    v-model.trim="projectForm.code"
                    placeholder="不填则系统自动生成" /></label
                ><label
                  >项目名称<input
                    v-model.trim="projectForm.name"
                    placeholder="请输入项目名称" /></label
                ><label
                  >项目状态<select v-model="projectForm.status">
                    <option value="" disabled>请选择项目状态</option>
                    <option
                      v-for="option in activeConfigOptions('project_status')"
                      :key="option.value"
                      :value="option.value"
                    >
                      {{ option.label }}
                    </option>
                  </select></label
                ><label
                  >项目大类<select v-model="projectForm.project_type">
                    <option value="" disabled>请选择项目大类</option>
                    <option
                      v-for="option in projectCategoryOptions"
                      :key="option.value"
                      :value="option.value"
                    >
                      {{ option.label }}
                    </option>
                  </select></label
                ><label
                  >项目小类<select v-model="projectForm.project_sub_category">
                    <option :value="null">
                      {{
                        projectForm.project_type
                          ? "暂不指定小类"
                          : "请先选择项目大类"
                      }}
                    </option>
                    <option
                      v-for="option in projectSubCategoryOptions(
                        projectForm.project_type,
                      )"
                      :key="option.value"
                      :value="option.value"
                    >
                      {{ option.label }}
                    </option>
                  </select></label
                ><label
                  >项目负责人<select v-model.number="projectForm.owner_user_id">
                    <option :value="0" disabled>请选择组织用户</option>
                    <option
                      v-for="person in demoUsers"
                      :key="person.id"
                      :value="person.id"
                    >
                      {{ person.name }} · {{ person.department_name }}
                    </option>
                  </select></label
                ><label
                  >项目部门<select v-model.number="projectForm.department_id">
                    <option :value="0" disabled>请选择组织部门</option>
                    <option
                      v-for="department in projectDepartmentOptions"
                      :key="department.id"
                      :value="department.id"
                    >
                      {{ department.path || department.name }}
                    </option></select
                  ><small class="form-helper" v-if="!departments.length"
                    >暂无启用部门，请先同步组织架构</small
                  ></label
                ><label
                  >客户<select v-model="projectForm.customer_id">
                    <option :value="null">暂不关联客户</option>
                    <option
                      v-for="customer in customers"
                      :key="customer.id"
                      :value="customer.id"
                    >
                      {{ customer.name }}
                    </option>
                  </select></label
                ><label
                  >工时填报<select v-model="projectForm.allow_worklog">
                    <option :value="true">允许填报</option>
                    <option :value="false">关闭填报</option>
                  </select></label
                ><label
                  >项目审批人<select
                    v-model.number="projectForm.approver_user_id"
                  >
                    <option :value="0" disabled>请选择组织用户</option>
                    <option
                      v-for="person in demoUsers"
                      :key="person.id"
                      :value="person.id"
                    >
                      {{ person.name }} · {{ person.department_name }}
                    </option>
                  </select></label
                ><label
                  >上级领导<select v-model.number="projectForm.leader_user_id">
                    <option :value="0" disabled>请选择组织用户</option>
                    <option
                      v-for="person in demoUsers"
                      :key="person.id"
                      :value="person.id"
                    >
                      {{ person.name }} · {{ person.department_name }}
                    </option>
                  </select></label
                ><label
                  >开始日期<input
                    v-model="projectForm.start_date"
                    type="date" /></label
                ><label
                  >计划结束日期<input
                    v-model="projectForm.planned_end_date"
                    type="date" /></label
                ><label class="project-description-field"
                  >项目说明<textarea
                    v-model.trim="projectForm.description"
                    rows="4"
                    placeholder="填写项目目标、范围或交付说明"
                  ></textarea>
                </label>
              </div>
              <div class="form-footer">
                <button class="secondary" @click="resetProjectForm">取消</button
                ><button
                  class="primary"
                  :disabled="!departments.length"
                  @click="saveProject"
                >
                  保存项目
                </button>
              </div>
            </section>
          </div>
        </section>

        <div v-if="projectMembersModalOpen && selectedMembersProject" class="modal-backdrop">
          <section class="modal-card wide-modal project-members-modal" @click.stop>
            <div class="modal-head">
              <div>
                <div class="eyebrow">项目人员</div>
                <h2>{{ selectedMembersProject.name }}</h2>
                <p class="muted">{{ selectedMembersProject.code }} · 负责人 {{ selectedMembersProject.owner_name }} · 有效人员 {{ projectMembers.filter(item => item.status === 'ACTIVE').length }} 人</p>
              </div>
              <button class="modal-close" aria-label="关闭项目人员" @click="closeProjectMembersModal">×</button>
            </div>
            <div class="project-members-toolbar">
              <input v-model.trim="projectMembersKeyword" type="search" placeholder="搜索姓名、邮箱或部门" />
              <label class="member-history-toggle"><input v-model="projectMembersIncludeInactive" type="checkbox" />查看已退出人员</label>
              <button class="primary" @click="openOrganizationPicker">＋ 添加项目人员</button>
            </div>
            <div v-if="projectMembersLoading" class="empty-state">正在加载项目人员…</div>
            <div v-else class="table-wrap">
              <table class="data-table project-members-table">
                <thead><tr><th>人员</th><th>部门</th><th>角色</th><th>加入时间</th><th>状态</th><th>操作</th></tr></thead>
                <tbody>
                  <tr v-for="member in filteredProjectMembers" :key="member.id">
                    <td><strong>{{ member.user_name }}</strong><small>{{ member.email || '未配置邮箱' }}</small></td>
                    <td>{{ member.department_path || member.department_name }}</td>
                    <td><span class="tag" :class="member.member_role === 'OWNER' ? 'teal' : 'neutral'">{{ member.member_role === 'OWNER' ? '项目负责人' : '项目成员' }}</span></td>
                    <td>{{ formatDateTime(member.joined_at) }}</td>
                    <td><span class="tag" :class="member.status === 'ACTIVE' ? 'success' : 'neutral'">{{ member.status === 'ACTIVE' ? '有效' : '已退出' }}</span></td>
                    <td>
                      <span v-if="member.member_role === 'OWNER'" class="muted">固定</span>
                      <button v-else-if="member.status === 'ACTIVE'" class="text-button danger-button" @click="removeProjectMember(member)">移除</button>
                      <button v-else class="text-button" @click="openOrganizationPicker">重新加入</button>
                    </td>
                  </tr>
                </tbody>
              </table>
              <div v-if="!filteredProjectMembers.length" class="empty">暂无符合条件的项目人员</div>
            </div>
          </section>
        </div>

        <div v-if="organizationPickerOpen && selectedMembersProject" class="modal-backdrop organization-picker-backdrop">
          <section class="modal-card wide-modal organization-picker-modal" @click.stop>
            <div class="modal-head">
              <div><div class="eyebrow">添加项目人员</div><h2>从组织架构选择人员</h2><p class="muted">可跨部门多选；已加入项目的人员不可重复选择。</p></div>
              <button class="modal-close" aria-label="关闭人员选择" @click="closeOrganizationPicker">×</button>
            </div>
            <div class="organization-picker-layout">
              <aside class="organization-department-list">
                <button :class="{ active: organizationPickerDepartmentId === 0 }" @click="organizationPickerDepartmentId = 0">全部人员 <span>{{ demoUsers.length }}</span></button>
                <button
                  v-for="node in projectDepartmentTree"
                  :key="node.department.id"
                  :class="{ active: organizationPickerDepartmentId === node.department.id }"
                  :style="{ paddingLeft: `${10 + node.depth * 14}px` }"
                  @click="organizationPickerDepartmentId = node.department.id"
                >{{ node.department.name }}</button>
              </aside>
              <div class="organization-user-panel">
                <input v-model.trim="organizationPickerKeyword" type="search" placeholder="搜索姓名、邮箱或部门" />
                <div class="organization-user-summary">在职人员 {{ organizationPickerUsers.length }} 人 · 已选择 {{ organizationPickerSelectedIds.length }} 人</div>
                <div class="organization-user-list">
                  <label v-for="person in organizationPickerUsers" :key="person.id" :class="{ disabled: activeProjectMemberIds.has(person.id) }">
                    <input
                      type="checkbox"
                      :checked="organizationPickerSelectedIds.includes(person.id)"
                      :disabled="activeProjectMemberIds.has(person.id)"
                      @change="toggleOrganizationUser(person.id)"
                    />
                    <span><strong>{{ person.name }}</strong><small>{{ person.department_path || person.department_name }}<template v-if="person.email"> · {{ person.email }}</template></small></span>
                    <em v-if="activeProjectMemberIds.has(person.id)">已加入</em>
                  </label>
                  <div v-if="!organizationPickerUsers.length" class="empty">没有匹配的在职人员</div>
                </div>
              </div>
            </div>
            <div class="form-footer organization-picker-footer">
              <span>已选择 {{ organizationPickerSelectedIds.length }} 人</span>
              <button class="secondary" @click="closeOrganizationPicker">取消</button>
              <button class="primary" :disabled="!organizationPickerSelectedIds.length || organizationPickerSaving" @click="addSelectedProjectMembers">{{ organizationPickerSaving ? '添加中…' : '添加所选人员' }}</button>
            </div>
          </section>
        </div>

        <div v-if="projectBudgetModalOpen && selectedBudgetProject" class="modal-backdrop">
          <section class="modal-card wide-modal budget-items-modal" @click.stop>
            <div class="modal-head">
              <div>
                <div class="eyebrow">项目预算项</div>
                <h2>{{ selectedBudgetProject.name }} · 预算项</h2>
                <p class="muted">项目总预算 = 启用预算项金额合计；已发生金额来自已复核的人工成本结转单、合同付款和项目费用。</p>
              </div>
              <button class="modal-close" aria-label="关闭预算项" @click="closeProjectBudgetModal">×</button>
            </div>
            <section class="workday-budget-section">
              <div class="workday-budget-head">
                <div><h3>工时预算</h3><p>按项目总人天控制工时提交，审批中工时已计入占用。</p></div>
                <div class="workday-budget-editor">
                  <label>项目人天预算<input v-model.number="projectWorkdayBudgetInput" type="number" min="0" step="0.5" /></label>
                  <span>人天</span>
                  <button class="primary compact-button" :disabled="projectWorkdayBudgetSaving" @click="saveProjectWorkdayBudget">
                    {{ projectWorkdayBudgetSaving ? '保存中…' : '保存工时预算' }}
                  </button>
                </div>
              </div>
              <div v-if="projectWorkdayBudget" class="workday-budget-metrics">
                <div><span>已占用</span><strong>{{ formatProjectDays(projectWorkdayBudget.occupied_days) }} 人天</strong></div>
                <div><span>已发生</span><strong>{{ formatProjectDays(projectWorkdayBudget.actual_days) }} 人天</strong></div>
                <div><span>剩余</span><strong :class="projectWorkdayBudget.remaining_days < 0 ? 'negative-number' : 'positive-number'">{{ formatProjectDays(projectWorkdayBudget.remaining_days) }} 人天</strong></div>
                <div><span>使用率</span><strong>{{ projectWorkdayBudget.usage_rate === null ? '未配置' : formatProjectDays(projectWorkdayBudget.usage_rate) + '%' }}</strong></div>
              </div>
              <div v-if="projectWorkdayBudget" class="workday-budget-track"><i :style="{ width: `${Math.min(100, Math.max(0, projectWorkdayBudget.usage_rate || 0))}%` }"></i></div>
            </section>
            <div class="budget-money-heading"><h3>金额预算</h3><span>固定 8 项预算</span></div>
            <div class="project-kpi-row compact-kpis">
              <section><span>总预算</span><strong>{{ moneyText(projectBudgetTotals.budget) }}</strong></section>
              <section><span>已发生</span><strong>{{ moneyText(projectBudgetTotals.actual) }}</strong></section>
              <section><span>{{ projectBudgetTotals.remaining >= 0 ? '预算剩余' : '预算超支' }}</span><strong :class="projectBudgetTotals.remaining >= 0 ? 'positive-number' : 'negative-number'">{{ moneyText(Math.abs(projectBudgetTotals.remaining)) }}</strong></section>
              <section><span>总使用率</span><strong>{{ projectBudgetTotals.rate === null ? '未设置预算' : formatProjectDays(projectBudgetTotals.rate) + '%' }}</strong></section>
            </div>
            <div class="table-toolbar">
              <button class="secondary compact-button" :disabled="projectBudgetLoading" @click="initializeProjectBudgetItems">按后台模板补齐</button>
              <span class="muted">预算项统一固定为 8 项，在这里维护本项目的预算金额与启用状态。</span>
            </div>
            <div v-if="projectBudgetLoading" class="empty-state">正在加载预算项…</div>
            <div v-else class="table-wrap">
              <table class="data-table budget-item-table">
                <thead>
                  <tr>
                    <th>预算项</th>
                    <th>适用来源</th>
                    <th>预算金额</th>
                    <th>已发生</th>
                    <th>剩余</th>
                    <th>启用</th>
                    <th>备注</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in projectBudgetItems" :key="item.id">
                    <td><strong>{{ item.name }}</strong><small>{{ item.code }}</small></td>
                    <td>{{ budgetSourceLabel(item.source_kind) }}</td>
                    <td><input v-model.number="item.budget_amount" class="inline-money-input" type="number" min="0" step="0.01" /></td>
                    <td>{{ moneyText(item.actual_amount) }}</td>
                    <td><strong :class="item.remaining_amount >= 0 ? 'positive-number' : 'negative-number'">{{ moneyText(Math.abs(item.remaining_amount)) }}</strong></td>
                    <td><input v-model="item.is_active" type="checkbox" /></td>
                    <td><input v-model.trim="item.remark" class="inline-remark-input" placeholder="备注" /></td>
                    <td><button class="text-button" @click="saveProjectBudgetItem(item)">保存</button></td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
        </div>

        <section
          v-else-if="page === 'projectDetail'"
          class="page-view project-detail-v3-page"
        >
          <template v-if="selectedManagedProject">
            <div class="project-detail-hero">
              <div>
                <button
                  class="text-button project-back"
                  @click="go('projects')"
                >
                  ← 返回项目列表
                </button>
                <div class="project-detail-title-row">
                  <h1>{{ selectedManagedProject.name }}</h1>
                  <span
                    class="tag"
                    :class="
                      selectedManagedProject.status === 'ACTIVE'
                        ? 'success'
                        : 'warning'
                    "
                  >
                    {{
                      optionLabel(
                        "project_status",
                        selectedManagedProject.status,
                      )
                    }}
                  </span>
                </div>
                <p>
                  {{ selectedManagedProject.code }} ·
                  {{
                    optionLabel(
                      "project_type",
                      selectedManagedProject.project_type,
                    )
                  }}
                  ·
                  {{
                    selectedManagedProject.department_path ||
                    selectedManagedProject.department_name ||
                    "未配置部门"
                  }}
                </p>
              </div>
              <div class="actions">
                <button
                  class="secondary"
                  @click="editProject(selectedManagedProject)"
                >
                  编辑项目信息
                </button>
              </div>
            </div>

            <nav class="project-detail-tabs" aria-label="项目详情模块">
              <button
                type="button"
                :class="{ active: projectDetailTab === 'overview' }"
                @click="projectDetailTab = 'overview'"
              >
                概况
              </button>
              <button
                type="button"
                :class="{ active: projectDetailTab === 'info' }"
                @click="projectDetailTab = 'info'"
              >
                基本信息
              </button>
              <button
                type="button"
                :class="{ active: projectDetailTab === 'team' }"
                @click="projectDetailTab = 'team'"
              >
                人员与工时
              </button>
              <button
                type="button"
                :class="{ active: projectDetailTab === 'budget' }"
                @click="projectDetailTab = 'budget'"
              >
                预算
              </button>
              <button
                type="button"
                :class="{ active: projectDetailTab === 'finance' }"
                @click="projectDetailTab = 'finance'"
              >
                合同与资金
              </button>
              <button
                v-if="canManage('project_expenses')"
                type="button"
                :class="{ active: projectDetailTab === 'expenses' }"
                @click="openProjectExpenseTab"
              >
                费用明细
              </button>
              <button
                type="button"
                :class="{ active: projectDetailTab === 'audit' }"
                @click="projectDetailTab = 'audit'; loadProjectAudit()"
              >
                操作记录
              </button>
            </nav>

            <template v-if="projectDetailTab === 'overview'">
              <div v-if="projectAnalysisLoading && !projectAnalysis" class="card project-analysis-state">
                <div class="loading-spinner"></div>
                <strong>正在加载项目经营分析</strong>
                <span class="muted">正在汇总工时、合同阶段和收付款数据</span>
              </div>
              <div v-else-if="projectAnalysis" class="project-analysis-page">
                <section class="project-analysis-kpis">
                  <div><span>收入合同</span><strong>{{ moneyText(projectAnalysis.kpis.contract_income) }}</strong><small>已收 {{ moneyText(projectAnalysis.kpis.received) }}</small></div>
                  <div><span>支出合同</span><strong>{{ moneyText(projectAnalysis.kpis.contract_expense) }}</strong><small>已付 {{ moneyText(projectAnalysis.kpis.paid) }}</small></div>
                  <div><span>总成本</span><strong>{{ moneyText(projectAnalysis.cost.total_cost) }}</strong><small>总预算 {{ moneyText(projectAnalysis.cost.budget_cost) }}</small></div>
                  <div class="expense-kpi"><span>项目费用</span><strong>{{ moneyText(projectAnalysis.cost.expense_cost) }}</strong><small>非合同费用，归集到预算项</small></div>
                  <div><span>毛利 / 毛利率</span><strong :class="projectAnalysis.kpis.gross_profit >= 0 ? 'positive-number' : 'negative-number'">{{ moneyText(projectAnalysis.kpis.gross_profit) }}</strong><small>{{ projectAnalysis.kpis.received > 0 ? formatProjectDays(projectAnalysis.kpis.gross_profit / projectAnalysis.kpis.received * 100) + '%' : '暂无收入基准' }} · 现金口径</small></div>
                  <div><span>未完成预警</span><strong class="negative-number">{{ projectAnalysis.warnings.length }}</strong><small>严重 {{ projectAnalysis.warnings.filter((item) => item.level === 'CRITICAL').length }} · 预警 {{ projectAnalysis.warnings.filter((item) => item.level === 'WARNING').length }}</small></div>
                </section>

                <div class="project-analysis-grid">
                  <section class="card project-analysis-card">
                    <div class="section-head"><div><h2>成本组成与预算执行</h2><p class="muted">人工成本来自已复核的人工成本结转单，合同成本来自已复核的合同付款，项目费用来自已复核的费用单</p></div><span class="muted">更新于 {{ projectAnalysis.as_of }}</span></div>
                    <div class="project-analysis-body">
                      <div class="analysis-budget-overview">
                        <div class="analysis-budget-primary">
                          <div class="analysis-budget-figures"><span><small>总预算</small><strong>{{ moneyText(projectAnalysis.cost.budget_cost) }}</strong></span><span><small>实际总成本</small><strong>{{ moneyText(projectAnalysis.cost.total_cost) }}</strong></span><span><small>{{ projectAnalysis.cost.remaining_cost >= 0 ? '预算剩余' : '预算超支' }}</small><strong :class="projectAnalysis.cost.remaining_cost >= 0 ? 'positive-number' : 'negative-number'">{{ moneyText(Math.abs(projectAnalysis.cost.remaining_cost)) }}</strong></span></div>
                          <div class="analysis-overall-progress"><div><span>总预算使用率</span><strong :class="(projectAnalysis.cost.cost_usage_rate || 0) >= 80 ? 'warning-number' : ''">{{ projectAnalysis.cost.cost_usage_rate === null ? '未设置预算' : formatProjectDays(projectAnalysis.cost.cost_usage_rate) + '%' }}</strong></div><div class="analysis-progress cost"><i :style="{ width: `${Math.min(100, Math.max(0, projectAnalysis.cost.cost_usage_rate || 0))}%` }"></i></div><small>总预算由本项目启用的 8 类预算项金额合计。</small></div>
                        </div>
                        <div class="analysis-cost-breakdown">
                          <div class="analysis-subhead"><span>实际成本组成</span><strong>{{ moneyText(projectAnalysis.cost.total_cost) }}</strong></div>
                          <div class="analysis-cost-row personnel"><div><span><i></i>人员成本</span><strong>{{ moneyText(projectAnalysis.cost.personnel_cost) }}</strong><small>{{ projectAnalysis.cost.total_cost ? formatProjectDays(projectAnalysis.cost.personnel_cost / projectAnalysis.cost.total_cost * 100) : '0.0' }}%</small></div><div><i :style="{ width: analysisCostCompositionWidth(projectAnalysis.cost.personnel_cost) }"></i></div></div>
                          <div class="analysis-cost-row contract"><div><span><i></i>合同成本</span><strong>{{ moneyText(projectAnalysis.cost.contract_cost) }}</strong><small>{{ projectAnalysis.cost.total_cost ? formatProjectDays(projectAnalysis.cost.contract_cost / projectAnalysis.cost.total_cost * 100) : '0.0' }}%</small></div><div><i :style="{ width: analysisCostCompositionWidth(projectAnalysis.cost.contract_cost) }"></i></div></div>
                          <div class="analysis-cost-row expense"><div><span><i></i>项目费用</span><strong>{{ moneyText(projectAnalysis.cost.expense_cost) }}</strong><small>{{ projectAnalysis.cost.total_cost ? formatProjectDays(projectAnalysis.cost.expense_cost / projectAnalysis.cost.total_cost * 100) : '0.0' }}%</small></div><div><i :style="{ width: analysisCostCompositionWidth(projectAnalysis.cost.expense_cost) }"></i></div></div>
                        </div>
                      </div>
                      <div class="analysis-budget-control">
                        <div class="analysis-subhead"><span>预算项控制</span><small>人工费用独立结转，其余预算项由合同付款和项目费用共同占用</small></div>
                        <div class="analysis-budget-metrics">
                        <div><div class="analysis-metric-line"><span>人工费用</span><strong>{{ projectAnalysis.cost.personnel_cost_usage_rate === null ? '暂无基准' : formatProjectDays(projectAnalysis.cost.personnel_cost_usage_rate) + '%' }}</strong></div><div class="analysis-progress info"><i :style="{ width: `${Math.min(100, Math.max(0, projectAnalysis.cost.personnel_cost_usage_rate || 0))}%` }"></i></div><small>已用 {{ moneyText(projectAnalysis.cost.personnel_cost) }} / 预算 {{ moneyText(projectAnalysis.cost.personnel_cost_budget_base) }}</small></div>
                        <div><div class="analysis-metric-line"><span>非人工预算</span><strong>{{ projectAnalysis.cost.expense_budget_usage_rate === null ? '未设置预算' : formatProjectDays(projectAnalysis.cost.expense_budget_usage_rate) + '%' }}</strong></div><div class="analysis-progress expense"><i :style="{ width: `${Math.min(100, Math.max(0, projectAnalysis.cost.expense_budget_usage_rate || 0))}%` }"></i></div><small>合同成本 + 项目费用 {{ moneyText(projectAnalysis.cost.contract_cost + projectAnalysis.cost.expense_cost) }} / 预算 {{ moneyText(projectAnalysis.cost.expense_budget) }}</small></div>
                        <div><div class="analysis-metric-line"><span>{{ projectAnalysis.cost.remaining_cost >= 0 ? '预算剩余' : '预算超支' }}</span><strong :class="projectAnalysis.cost.remaining_cost >= 0 ? 'positive-number' : 'negative-number'">{{ moneyText(Math.abs(projectAnalysis.cost.remaining_cost)) }}</strong></div><div class="analysis-progress cost"><i :style="{ width: `${Math.min(100, Math.max(0, projectAnalysis.cost.cost_usage_rate || 0))}%` }"></i></div><small>总预算 - 人工/合同/费用实际成本</small></div>
                        </div>
                      </div>
                      <div class="analysis-trend"><div class="analysis-subhead"><span>近 6 个月成本趋势</span><span class="analysis-legend"><i class="personnel"></i>人员 <i class="contract"></i>合同 <i class="expense"></i>费用</span></div><div class="analysis-trend-chart"><div v-for="item in projectAnalysis.cost.monthly_trend" :key="item.month" class="analysis-trend-month"><div class="analysis-trend-stack"><i class="personnel" :style="{ height: analysisTrendHeight(item.personnel_cost) }"></i><i class="contract" :style="{ height: analysisTrendHeight(item.contract_cost) }"></i><i class="expense" :style="{ height: analysisTrendHeight(item.expense_cost) }"></i></div><small>{{ item.month.slice(5) }}月</small></div></div></div>
                    </div>
                  </section>

                  <section class="card project-analysis-card project-closeout-card">
                    <div class="section-head"><div><h2>结项资金风险</h2><p class="muted">按计划结项日期拆分结项前后风险</p></div><span class="tag" :class="analysisStatusClass(projectAnalysis.closeout.status)">{{ analysisCloseoutLabel(projectAnalysis.closeout.status) }}</span></div>
                    <div class="project-analysis-body"><div class="analysis-closeout-banner"><div class="analysis-closeout-days"><strong>{{ projectAnalysis.closeout.days_to_close === null ? '--' : Math.abs(projectAnalysis.closeout.days_to_close) }}</strong><span>{{ projectAnalysis.closeout.days_to_close !== null && projectAnalysis.closeout.days_to_close < 0 ? '天已过' : '天' }}</span></div><div><strong>{{ projectAnalysis.closeout.days_to_close === null ? '尚未设置计划结项日期' : projectAnalysis.closeout.days_to_close < 0 ? '项目已超过计划结项日期' : projectAnalysis.closeout.days_to_close <= 7 ? '项目即将结项' : '项目进入结项准备窗口' }}</strong><p>{{ projectAnalysis.closeout.planned_end_date || '请补充项目计划结项日期' }}</p></div></div><div class="analysis-closeout-metrics"><div class="income"><span>结项前待收</span><strong>{{ moneyText(projectAnalysis.closeout.before_close_receivable) }}</strong><small>收入阶段未收</small></div><div class="expense"><span>结项前待付</span><strong>{{ moneyText(projectAnalysis.closeout.before_close_payable) }}</strong><small>支出阶段未付</small></div><div><span>结项后待收</span><strong>{{ moneyText(projectAnalysis.closeout.after_close_receivable) }}</strong><small>后续收入阶段</small></div><div><span>结项后待付</span><strong>{{ moneyText(projectAnalysis.closeout.after_close_payable) }}</strong><small>后续支出阶段</small></div></div><div class="analysis-closeout-note"><span class="status-marker" :class="projectAnalysis.closeout.status === 'NORMAL' ? 'success' : 'danger'"></span><div><strong>{{ projectAnalysis.closeout.status === 'NORMAL' ? '结项资金计划正常' : '结项资金未闭合' }}</strong><p>未排期待收 {{ moneyText(projectAnalysis.closeout.unscheduled_receivable) }} · 未排期待付 {{ moneyText(projectAnalysis.closeout.unscheduled_payable) }}</p></div></div></div>
                  </section>
                </div>

                <section class="card project-analysis-card project-settlement-card"><div class="section-head"><div><h2>合同阶段收付款分析</h2><p class="muted">阶段结算率和合同收付款单笔数直接展示，未审批单据不计入已收已付</p></div><div class="analysis-settlement-summary"><span>待审批合同收款 <strong>{{ moneyText(projectAnalysis.settlement.pending_approval_receipt_amount) }}</strong></span><span>待审批合同付款 <strong>{{ moneyText(projectAnalysis.settlement.pending_approval_payment_amount) }}</strong></span></div></div><div class="analysis-settlement-tabs"><button :class="{ active: analysisSettlementTab === 'income' }" @click="analysisSettlementTab = 'income'">收入合同 <span>{{ projectAnalysis.settlement.income_contracts.length }}</span></button><button :class="{ active: analysisSettlementTab === 'expense' }" @click="analysisSettlementTab = 'expense'">支出合同 <span>{{ projectAnalysis.settlement.expense_contracts.length }}</span></button></div><div v-if="!analysisContracts.length" class="project-analysis-empty">当前项目暂无{{ analysisSettlementTab === 'income' ? '收入' : '支出' }}合同</div><div v-for="contract in analysisContracts" :key="contract.id" class="analysis-contract-block"><div class="analysis-contract-summary"><div><button class="text-button contract-name-link" @click="openContractDetail({ id: contract.id } as ProjectContract)"><strong>{{ contract.name }}</strong></button><small>{{ contract.contract_no }} · {{ contract.counterparty_name }}</small></div><div><strong>{{ moneyText(contract.amount) }}</strong><small>已{{ analysisSettlementTab === 'income' ? '收' : '付' }} {{ moneyText(contract.settled_amount) }} · {{ contract.settlement_rate === null ? '暂无进度' : formatProjectDays(contract.settlement_rate) + '%' }}</small></div></div><div class="analysis-stage-head"><span>合同阶段</span><span>计划金额</span><span>已{{ analysisSettlementTab === 'income' ? '收' : '付' }}</span><span>未{{ analysisSettlementTab === 'income' ? '收' : '付' }}</span><span>结算率</span><span>{{ analysisSettlementTab === 'income' ? '合同收款单' : '合同付款单' }}</span><span>状态</span></div><div v-for="stage in contract.stages" :id="`analysis-stage-${stage.id}`" :key="stage.id" class="analysis-stage-block"><div class="analysis-stage-row"><div class="analysis-stage-name"><strong>{{ stage.name }}</strong><small>{{ stage.planned_date || '未排期' }} · {{ stage.days_to_due === null ? '暂无计划日期' : stage.days_to_due < 0 ? '逾期 ' + Math.abs(stage.days_to_due) + ' 天' : '距到期 ' + stage.days_to_due + ' 天' }}</small></div><strong class="analysis-stage-amount analysis-stage-planned">{{ moneyText(stage.planned_amount) }}</strong><span class="analysis-stage-amount analysis-stage-settled">{{ moneyText(stage.settled_amount) }}</span><strong class="analysis-stage-amount analysis-stage-remaining" :class="stage.warning_level === 'CRITICAL' ? 'negative-number' : stage.warning_level === 'WARNING' ? 'warning-number' : ''">{{ moneyText(stage.remaining_amount) }}</strong><span class="analysis-stage-amount analysis-stage-rate">{{ stage.settlement_rate === null ? '暂无' : formatProjectDays(stage.settlement_rate) + '%' }}</span><span class="analysis-stage-amount analysis-stage-docs">{{ stage.settled_document_count }} 笔</span><span class="analysis-stage-status"><span class="tag" :class="analysisStatusClass(stage.status)">{{ analysisStatusLabel(stage.status) }}</span></span></div></div></div></section>

                <section class="card project-analysis-card project-warning-card"><div class="section-head"><div><h2>风险与待处理事项</h2><p class="muted">按严重程度排序，点击处理按钮定位来源</p></div><span class="muted">共 {{ projectAnalysis.warnings.length }} 项</span></div><div v-if="!projectAnalysis.warnings.length" class="project-analysis-empty">当前项目暂无风险事项</div><div v-else class="analysis-warning-list"><div v-for="(warning, index) in projectAnalysis.warnings" :key="`${warning.warning_type}-${warning.source_id || index}`" class="analysis-warning-row"><span class="analysis-warning-icon" :class="analysisWarningClass(warning.level)">{{ warning.level === 'CRITICAL' ? '!' : warning.level === 'WARNING' ? '△' : 'i' }}</span><div><strong>{{ warning.title }}</strong><p>{{ warning.detail }}</p></div><button class="secondary compact-button" @click="focusProjectAnalysisWarning(warning)">{{ analysisWarningLabel(warning.level) === '严重' ? '处理' : '查看' }}</button></div></div></section>
              </div>
              <div v-else class="card project-analysis-state error-state"><strong>项目经营分析加载失败</strong><span class="muted">{{ projectAnalysisError || '暂时无法获取分析数据' }}</span><button class="secondary" @click="refreshProjectFinance">重新加载</button></div>
            </template>

            <section v-else-if="projectDetailTab === 'info'" class="card project-info-card project-tab-panel">
              <div class="section-head">
                <div>
                  <h2>基本信息</h2>
                  <p class="muted">项目主数据与工时填报开关</p>
                </div>
                <button class="secondary" @click="editProject(selectedManagedProject)">编辑信息</button>
              </div>
              <dl class="project-info-list">
                <div><dt>项目编码</dt><dd>{{ selectedManagedProject.code }}</dd></div>
                <div><dt>项目名称</dt><dd>{{ selectedManagedProject.name }}</dd></div>
                <div><dt>项目大类</dt><dd>{{ projectCategoryLabelOf(selectedManagedProject.project_type) }}</dd></div>
                <div><dt>项目小类</dt><dd>{{ selectedManagedProject.project_sub_category_label || projectSubCategoryLabelOf(selectedManagedProject.project_sub_category) }}</dd></div>
                <div><dt>项目状态</dt><dd>{{ optionLabel("project_status", selectedManagedProject.status) }}</dd></div>
                <div><dt>所属部门</dt><dd>{{ selectedManagedProject.department_path }}</dd></div>
                <div><dt>客户</dt><dd>{{ selectedManagedProject.customer_name || "未关联" }}</dd></div>
                <div><dt>开始日期</dt><dd>{{ selectedManagedProject.start_date || "未设置" }}</dd></div>
                <div><dt>计划结束</dt><dd>{{ selectedManagedProject.planned_end_date || "未设置" }}</dd></div>
                <div><dt>工时填报</dt><dd>{{ selectedManagedProject.allow_worklog ? "允许" : "关闭" }}</dd></div>
                <div class="wide"><dt>项目说明</dt><dd>{{ selectedManagedProject.description || "暂无项目说明" }}</dd></div>
              </dl>
            </section>

            <section v-else-if="projectDetailTab === 'team'" class="card project-tab-panel">
              <div class="section-head">
                <div>
                  <h2>人员与工时</h2>
                  <p class="muted">项目人员决定可填报范围，工时明细按已审批口径汇总</p>
                </div>
                <button class="secondary" @click="openProjectMembersModal(selectedManagedProject)">管理项目人员</button>
              </div>
              <dl class="project-info-list project-team-list">
                <div><dt>项目负责人</dt><dd>{{ selectedManagedProject.owner_name }}</dd></div>
                <div><dt>项目审批人</dt><dd>{{ selectedManagedProject.approver_name || "未配置" }}</dd></div>
                <div><dt>上级领导</dt><dd>{{ selectedManagedProject.leader_name || "未配置" }}</dd></div>
                <div><dt>有效项目人员</dt><dd>{{ selectedManagedProject.project_member_count || 0 }} 人</dd></div>
                <div><dt>已发生人天</dt><dd>{{ formatProjectDays(selectedManagedProject.actual_days) }} 天</dd></div>
              </dl>
              <div class="project-tab-subhead">
                <strong>项目工时明细</strong>
                <span>{{ projectDetailWorklogs.length }} 条记录</span>
              </div>
              <div v-if="!projectDetailWorklogs.length" class="empty">该项目暂无工时记录。</div>
              <div v-else class="table-wrap">
                <table class="v3-ops-table">
                  <thead>
                    <tr>
                      <th>填报人</th>
                      <th>日期</th>
                      <th>阶段</th>
                      <th>天数</th>
                      <th>状态</th>
                      <th>工作内容</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="item in projectDetailWorklogs.slice(0, 50)" :key="item.id">
                      <td>{{ item.user_name_snapshot || "—" }}</td>
                      <td>{{ item.start_date }}</td>
                      <td>{{ item.stage }}</td>
                      <td>{{ item.quantity }} 天</td>
                      <td><span class="tag" :class="statusClass(item.status)">{{ statusLabel(item.status) }}</span></td>
                      <td>{{ item.description }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </section>

            <section v-else-if="projectDetailTab === 'budget'" class="card project-tab-panel">
              <div class="section-head">
                <div>
                  <h2>预算项执行</h2>
                  <p class="muted">项目总预算由预算项合计，实际成本按人工费用、合同付款和项目费用归集。</p>
                </div>
                <button class="secondary" @click="openProjectBudgetModal(selectedManagedProject)">维护预算项</button>
              </div>
              <div class="project-kpi-row project-budget-kpis">
                <section><span>总预算</span><strong>{{ moneyText(projectAnalysis?.cost.budget_cost ?? selectedManagedProject.budget_cost) }}</strong><small>启用预算项合计</small></section>
                <section><span>实际总成本</span><strong>{{ moneyText(projectAnalysis?.cost.total_cost ?? selectedManagedProject.actual_cost) }}</strong><small>人工 + 合同 + 费用</small></section>
                <section><span>人工费用</span><strong>{{ moneyText(selectedManagedProject.personnel_cost) }}</strong><small>已复核的人工成本结转单</small></section>
                <section><span>已发生合同成本</span><strong>{{ moneyText(selectedManagedProject.actual_contract_cost) }}</strong><small>已审批付款，扣除冲销</small></section>
                <section><span>已发生项目费用</span><strong>{{ moneyText(selectedManagedProject.actual_expense_cost) }}</strong><small>费用审批通过后确认</small></section>
                <section :class="{ 'budget-remaining': true, negative: selectedManagedProject.remaining_cost < 0 }"><span>预算剩余</span><strong>{{ moneyText(selectedManagedProject.remaining_cost) }}</strong><small>预算减去实际总成本</small></section>
              </div>
              <div class="project-progress-block cost">
                <div><span>成本执行率</span><strong>{{ selectedManagedProject.cost_usage_rate === null ? "未设置预算" : formatProjectDays(selectedManagedProject.cost_usage_rate) + "%" }}</strong></div>
                <div class="project-progress-track"><i :style="{ width: `${Math.min(100, Math.max(0, selectedManagedProject.cost_usage_rate || 0))}%` }"></i></div>
              </div>
              <div v-if="projectAnalysis?.cost.budget_items?.length" class="table-wrap">
                <table class="v3-ops-table budget-item-table">
                  <thead><tr><th>预算项</th><th>适用来源</th><th>预算金额</th><th>已发生</th><th>剩余</th><th>使用率</th></tr></thead>
                  <tbody>
                    <tr v-for="item in projectAnalysis.cost.budget_items.filter(row => row.is_active)" :key="item.id">
                      <td><strong>{{ item.name }}</strong><small>{{ item.code }}</small></td>
                      <td>{{ budgetSourceLabel(item.source_kind) }}</td>
                      <td>{{ moneyText(item.budget_amount) }}</td>
                      <td>{{ moneyText(item.actual_amount) }}</td>
                      <td><strong :class="item.remaining_amount >= 0 ? 'positive-number' : 'negative-number'">{{ moneyText(Math.abs(item.remaining_amount)) }}</strong></td>
                      <td>{{ item.usage_rate === null ? '未设置预算' : formatProjectDays(item.usage_rate) + '%' }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </section>

            <section v-else-if="projectDetailTab === 'finance'" class="card project-tab-panel">
              <div class="section-head">
                <div>
                  <h2>合同与资金</h2>
                  <p class="muted">收入合同、支出合同及对应收付款汇总</p>
                </div>
                <div class="actions">
                  <button v-if="canManage('contracts')" class="secondary" @click="go('projectContracts')">合同管理</button>
                  <button v-if="canManage('receipts')" class="secondary" @click="go('projectReceipts')">收款</button>
                  <button v-if="canManage('payments')" class="secondary" @click="go('projectPayments')">付款</button>
                </div>
              </div>
              <div class="project-money-grid">
                <div><span>合同收入</span><strong>{{ moneyText(projectFinance?.contract_income) }}</strong></div>
                <div><span>合同成本</span><strong>{{ moneyText(projectFinance?.contract_expense) }}</strong></div>
                <div><span>已收 / 应收</span><strong>{{ moneyText(projectFinance?.received) }} / {{ moneyText(projectFinance?.receivable) }}</strong></div>
                <div><span>已付 / 应付</span><strong>{{ moneyText(projectFinance?.paid) }} / {{ moneyText(projectFinance?.payable) }}</strong></div>
                <div><span>毛利</span><strong>{{ moneyText(projectFinance?.gross_profit) }}</strong></div>
              </div>
              <nav class="project-finance-tabs" aria-label="项目资金明细">
                <button type="button" :class="{ active: projectFinanceTab === 'contracts' }" @click="projectFinanceTab = 'contracts'">合同与阶段</button>
                <button type="button" :class="{ active: projectFinanceTab === 'receipts' }" @click="projectFinanceTab = 'receipts'">合同收款单 <span>{{ projectDetailReceipts.length }}</span></button>
                <button type="button" :class="{ active: projectFinanceTab === 'payments' }" @click="projectFinanceTab = 'payments'">合同付款单 <span>{{ projectDetailPayments.length }}</span></button>
              </nav>
              <template v-if="projectFinanceTab === 'contracts'">
                <div v-if="!selectedProjectContracts.length" class="empty">该项目暂无合同。</div>
                <template v-else>
                <section class="project-contract-group">
                  <div class="project-tab-subhead"><strong>收入合同</strong><span>{{ selectedProjectIncomeContracts.length }} 份</span></div>
                  <div v-if="!selectedProjectIncomeContracts.length" class="empty">该项目暂无收入合同。</div>
                  <div v-else class="table-wrap">
                    <table class="v3-ops-table project-contract-table">
                      <thead><tr><th>合同</th><th>客户</th><th>含税金额</th><th>已确认</th><th>状态</th></tr></thead>
                      <tbody>
                        <tr v-for="item in selectedProjectIncomeContracts" :key="item.id">
                          <td><button class="text-button contract-name-link" @click="openContractDetail(item)"><strong>{{ item.name }}</strong></button><small>{{ item.contract_no }}</small></td>
                          <td>{{ item.counterparty_name }}</td>
                          <td>{{ moneyText(item.amount) }}</td>
                          <td>{{ moneyText(item.settled_amount) }}</td>
                          <td>{{ contractStatusLabel(item.status) }}</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </section>
                <section class="project-contract-group">
                  <div class="project-tab-subhead"><strong>支出合同</strong><span>{{ selectedProjectExpenseContracts.length }} 份</span></div>
                  <div v-if="!selectedProjectExpenseContracts.length" class="empty">该项目暂无支出合同。</div>
                  <div v-else class="table-wrap">
                    <table class="v3-ops-table project-contract-table">
                      <thead><tr><th>合同</th><th>供应商</th><th>预算项</th><th>含税金额</th><th>已确认</th><th>状态</th></tr></thead>
                      <tbody>
                        <tr v-for="item in selectedProjectExpenseContracts" :key="item.id">
                          <td><button class="text-button contract-name-link" @click="openContractDetail(item)"><strong>{{ item.name }}</strong></button><small>{{ item.contract_no }}</small></td>
                          <td>{{ item.counterparty_name }}</td>
                          <td>{{ item.budget_item_name || '未归集' }}</td>
                          <td>{{ moneyText(item.amount) }}</td>
                          <td>{{ moneyText(item.settled_amount) }}</td>
                          <td>{{ contractStatusLabel(item.status) }}</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </section>
                </template>
                <section v-if="projectAnalysisContracts.length" class="project-finance-stage-summary">
                  <div class="project-tab-subhead"><strong>阶段计划与结算进度</strong><span>已审批收付款口径</span></div>
                  <div v-for="contract in projectAnalysisContracts" :key="contract.id" class="project-finance-stage-group">
                    <div class="project-finance-stage-title"><button class="text-button contract-name-link" @click="openContractDetail({ id: contract.id } as ProjectContract)"><strong>{{ contract.name }}</strong></button><span>{{ contract.contract_type === 'INCOME' ? '收入' : '支出' }} · {{ contract.counterparty_name }}</span></div>
                    <div v-if="!contract.stages.length" class="empty compact-empty">暂无阶段</div>
                    <div v-else class="table-wrap"><table class="v3-ops-table project-stage-summary-table"><thead><tr><th>阶段</th><th>计划日期</th><th>计划金额</th><th>已{{ contract.contract_type === 'INCOME' ? '收' : '付' }}</th><th>剩余</th><th>结算率</th><th>状态</th></tr></thead><tbody><tr v-for="stage in contract.stages" :key="stage.id"><td>{{ stage.name }}</td><td>{{ stage.planned_date || '未排期' }}</td><td>{{ moneyText(stage.planned_amount) }}</td><td>{{ moneyText(stage.settled_amount) }}</td><td :class="stage.remaining_amount > 0 ? 'warning-number' : 'positive-number'">{{ moneyText(stage.remaining_amount) }}</td><td>{{ stage.settlement_rate === null ? '暂无' : formatProjectDays(stage.settlement_rate) + '%' }}</td><td><span class="tag" :class="analysisStatusClass(stage.status)">{{ analysisStatusLabel(stage.status) }}</span></td></tr></tbody></table></div>
                  </div>
                </section>
              </template>
              <section v-else-if="projectFinanceTab === 'receipts'" class="project-finance-document-panel">
                <div class="project-tab-subhead"><strong>合同收款单</strong><span>共 {{ projectDetailReceipts.length }} 张</span></div>
                <div v-if="!projectDetailReceipts.length" class="empty">该项目暂无合同收款单。</div>
                <div v-else class="table-wrap"><table class="v3-ops-table"><thead><tr><th>合同收款单号</th><th>合同 / 阶段</th><th>付款方</th><th>含税金额</th><th>日期</th><th>状态</th><th>操作</th></tr></thead><tbody><tr v-for="item in projectDetailReceipts" :key="item.id"><td>{{ item.receipt_no }}</td><td><strong>{{ item.contract_name }}</strong><small>{{ item.stage_name || '未关联阶段' }}</small></td><td>{{ item.payer_name }}</td><td>{{ moneyText(item.amount) }}</td><td>{{ item.receipt_date }}</td><td><span class="tag" :class="cashStatusClass(item.status)">{{ cashStatusLabel(item.status) }}</span></td><td><button class="text-button" @click="openReceiptApproval(item)">查看详情</button></td></tr></tbody></table></div>
              </section>
              <section v-else class="project-finance-document-panel">
                <div class="project-tab-subhead"><strong>合同付款单</strong><span>共 {{ projectDetailPayments.length }} 张</span></div>
                <div v-if="!projectDetailPayments.length" class="empty">该项目暂无合同付款单。</div>
                <div v-else class="table-wrap"><table class="v3-ops-table"><thead><tr><th>合同付款单号</th><th>合同 / 阶段</th><th>收款方</th><th>含税金额</th><th>日期</th><th>状态</th><th>操作</th></tr></thead><tbody><tr v-for="item in projectDetailPayments" :key="item.id"><td>{{ item.payment_no }}</td><td><strong>{{ item.contract_name }}</strong><small>{{ item.stage_name || '未关联阶段' }}</small></td><td>{{ item.payee_name }}</td><td>{{ moneyText(item.amount) }}</td><td>{{ item.payment_date }}</td><td><span class="tag" :class="cashStatusClass(item.status)">{{ cashStatusLabel(item.status) }}</span></td><td><button class="text-button" @click="openPaymentApproval(item)">查看详情</button></td></tr></tbody></table></div>
              </section>
            </section>

            <section v-else-if="projectDetailTab === 'expenses'" class="card project-tab-panel">
              <div class="section-head"><div><h2>项目费用明细</h2><p class="muted">审批通过后计入项目成本，支付完成后计入已付</p></div><button v-if="canAction('project_expenses','CREATE')" class="primary" @click="openExpenseForm">＋ 新增费用</button></div>
              <div class="project-kpi-row project-budget-kpis"><section><span>非人工预算</span><strong>{{ moneyText(selectedManagedProject.expense_budget) }}</strong></section><section><span>合同成本</span><strong>{{ moneyText(selectedManagedProject.actual_contract_cost) }}</strong></section><section><span>项目费用</span><strong>{{ moneyText(selectedManagedProject.actual_expense_cost) }}</strong></section><section><span>非人工剩余</span><strong :class="selectedManagedProject.expense_budget_remaining < 0 ? 'negative-number' : ''">{{ moneyText(selectedManagedProject.expense_budget_remaining) }}</strong></section></div>
              <div v-if="!projectExpenses.length" class="empty">该项目暂无费用记录。</div><div v-else class="table-wrap"><table><thead><tr><th>单据编号</th><th>预算项</th><th>申请人</th><th>发生日期</th><th>含税金额</th><th>状态</th></tr></thead><tbody><tr v-for="item in projectExpenses" :key="item.id"><td><button class="detail-link" @click="openExpenseDetail(item)">{{ item.cost_no }}</button></td><td>{{ item.budget_item_name || '未归集' }}</td><td>{{ item.applicant_name }}</td><td>{{ item.occurred_on || item.accounting_month || '—' }}</td><td>{{ moneyText(item.amount) }}</td><td><span class="tag" :class="costEntryStatusClass(item.status)">{{ costEntryStatusLabel(item.status) }}</span></td></tr></tbody></table></div>
            </section>

            <section v-else-if="projectDetailTab === 'audit'" class="card project-tab-panel">
              <div class="section-head">
                <div>
                  <h2>操作记录</h2>
                  <p class="muted">项目、合同、收付款和预算变更审计</p>
                </div>
                <button class="secondary" @click="loadProjectAudit">刷新</button>
              </div>
              <div v-if="!projectAuditLogs.length" class="empty">暂无操作记录。</div>
              <div v-else class="audit-list">
                <div v-for="entry in projectAuditLogs" :key="entry.id" class="audit-row">
                  <div>
                    <strong>{{ auditActionLabel(entry.action) }}</strong>
                    <small>{{ entry.object_label || `${entry.object_type} #${entry.object_id}` }} · {{ entry.actor_name }}</small>
                  </div>
                  <div>
                    <span v-if="entry.old_status || entry.new_status" class="audit-status">{{ entry.old_status ? statusLabel(entry.old_status) : "—" }} → {{ entry.new_status ? statusLabel(entry.new_status) : "—" }}</span>
                    <small>{{ formatDateTime(entry.created_at) }}</small>
                  </div>
                  <p>{{ entry.description || `${auditActionLabel(entry.action)} · ${entry.object_label || `${entry.object_type} #${entry.object_id}`}` }}</p>
                  <p v-if="entry.comment" class="audit-comment">{{ entry.comment }}</p>
                </div>
              </div>
            </section>
          </template>
          <section v-else class="card empty">
            <h2>未选择项目</h2>
            <button class="primary" @click="go('projects')">
              返回项目列表
            </button>
          </section>
        </section>

        <section
          v-else-if="page === 'projectContracts'"
          class="page-view v3-ops-page"
        >
          <div class="page-head">
            <div>
              <div class="eyebrow">项目合同</div>
              <h1>项目合同</h1>
              <p class="muted">收入合同和支出合同分开维护，合同阶段用于收付款计划。</p>
            </div>
            <div class="actions">
              <button v-if="canAction('contracts', 'CREATE')" class="secondary" @click="openImport('contracts')">导入合同</button>
              <button v-if="canAction('contracts', 'CREATE')" class="primary" @click="openContractForm">＋ 新增合同</button>
            </div>
          </div>
          <div class="v3-tabs" role="tablist" aria-label="合同类型">
            <button
              type="button"
              :class="{ active: contractTab === 'INCOME' }"
              @click="selectContractTab('INCOME')"
            >
              收入合同
            </button>
            <button
              type="button"
              :class="{ active: contractTab === 'EXPENSE' }"
              @click="selectContractTab('EXPENSE')"
            >
              支出合同
            </button>
          </div>
          <section class="card v3-filter-card">
            <div class="v3-filters">
              <label>
                项目
                <select v-model.number="contractFilterProject">
                  <option :value="0">全部项目</option>
                  <option v-for="item in projects" :key="item.id" :value="item.id">
                    {{ item.name }}
                  </option>
                </select>
              </label>
              <label>
                合同类型
                <select v-model="contractFilterType" @change="contractFilterCounterparty = 0">
                  <option value="">全部类型</option>
                  <option value="INCOME">收入合同</option>
                  <option value="EXPENSE">支出合同</option>
                </select>
              </label>
              <label>
                往来单位
                <select v-model.number="contractFilterCounterparty">
                  <option :value="0">全部单位</option>
                  <option v-for="item in contractCounterpartyOptions" :key="item.id" :value="item.id">
                    {{ item.name }}
                  </option>
                </select>
              </label>
              <label>
                合同状态
                <select v-model="contractFilterStatus">
                  <option value="">全部状态</option>
                  <option value="ACTIVE">执行中</option>
                  <option value="COMPLETED">已完成</option>
                  <option value="DRAFT">草稿</option>
                </select>
              </label>
              <label>开始日期<input v-model="contractFilterStart" type="date" /></label>
              <label>结束日期<input v-model="contractFilterEnd" type="date" /></label>
              <label class="span-2">关键词<input v-model.trim="contractFilterKeyword" type="search" placeholder="合同名称或编号" @keyup.enter="refreshContracts" /></label>
              <div class="v3-filter-actions">
                <button class="primary" @click="refreshContracts">查询</button>
                <button class="secondary" @click="contractFilterProject = 0; contractFilterType = ''; contractFilterCounterparty = 0; contractFilterStatus = ''; contractFilterStart = ''; contractFilterEnd = ''; contractFilterKeyword = ''; refreshContracts()">重置</button>
              </div>
            </div>
          </section>
          <section class="card">
            <div class="section-head">
              <div>
                <h2>合同列表</h2>
                <p class="muted">共 {{ projectContracts.length }} 份合同</p>
              </div>
            </div>
            <div v-if="contractsLoading" class="empty">正在加载合同…</div>
            <div v-else-if="!projectContracts.length" class="empty">暂无合同，请先新增。</div>
            <div v-else class="table-wrap">
              <table class="v3-ops-table">
                <thead>
                  <tr>
                    <th>合同</th>
                    <th>类型</th>
                    <th>项目</th>
                    <th>往来单位</th>
                    <th>预算项</th>
                    <th>合同含税金额</th>
                    <th>结算进度</th>
                    <th>下一阶段</th>
                    <th>状态</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in projectContracts" :key="item.id">
                    <td>
                      <button class="text-button contract-name-link" @click="openContractDetail(item)"><strong>{{ item.name }}</strong></button>
                      <small>{{ item.contract_no }}</small>
                    </td>
                    <td>{{ contractTypeLabel(item.contract_type) }}</td>
                    <td>{{ item.project_name }}</td>
                    <td>{{ item.counterparty_name }}</td>
                    <td>{{ item.contract_type === 'EXPENSE' ? (item.budget_item_name || '未归集') : '—' }}</td>
                    <td>{{ moneyText(item.amount) }}</td>
                    <td><strong>{{ moneyText(item.settled_amount) }}</strong><small>{{ item.settlement_rate === null || item.settlement_rate === undefined ? "暂无" : formatProjectDays(item.settlement_rate) + "%" }} · 剩余 {{ moneyText(item.remaining_amount ?? Math.max(item.amount - item.settled_amount, 0)) }}</small></td>
                    <td>
                      {{ item.next_stage_name || (item.stage_count ? "全部阶段已完成" : "尚未设置阶段") }}
                      <small>{{ item.next_stage_name ? (item.next_stage_date || "未排期") + " · " : "" }}{{ item.stage_count }} 个阶段</small>
                    </td>
                    <td>{{ contractStatusLabel(item.status) }}</td>
                    <td>
                      <div class="table-actions">
                        <button class="text-button" @click="openContractStages(item)">查看阶段</button>
                        <button class="text-button" @click="editContract(item)">编辑</button>
                        <button v-if="item.status === 'DRAFT'" class="text-button" @click="activateContract(item)">激活</button>
                        <button class="text-button danger-text" @click="deleteContract(item)">删除</button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
          <div v-if="contractFormOpen" class="modal-backdrop">
             <section class="modal-card v3-modal" role="dialog" aria-modal="true">
              <div class="modal-head">
                <div>
                  <div class="eyebrow">合同表单</div>
                  <h2>{{ editingContractId ? "编辑合同" : "新增合同" }}</h2>
                </div>
                <button class="modal-close" aria-label="关闭弹窗" @click="resetContractForm">×</button>
              </div>
              <div class="form-grid">
                <label>合同编号<input v-model.trim="contractForm.contract_no" placeholder="例如：合同编号-2026-001" /></label>
                <label>合同名称<input v-model.trim="contractForm.name" placeholder="请输入合同名称" /></label>
                <div class="contract-project-field">
                  <label>
                    所属项目
                    <select v-model.number="contractForm.project_id">
                      <option :value="0" disabled>{{ contractProjectsLoading && !contractProjectOptions.length ? '正在加载项目…' : '请选择项目' }}</option>
                      <option v-for="item in contractProjectOptions" :key="item.id" :value="item.id">
                        {{ item.name }}
                      </option>
                    </select>
                  </label>
                  <button v-if="contractProjectsError" type="button" class="text-button" @click="refreshContractProjectOptions">项目加载失败，重新加载</button>
                </div>
                <label>
                  合同类型
                  <select v-model="contractForm.contract_type">
                    <option value="INCOME">收入合同</option>
                    <option value="EXPENSE">支出合同</option>
                  </select>
                </label>
                <label>
                  往来单位类型
                  <select v-model="contractForm.counterparty_type" @change="contractForm.counterparty_id = 0">
                    <option value="CUSTOMER">客户</option>
                    <option value="SUPPLIER">供应商</option>
                  </select>
                </label>
                <label>
                  往来单位
                  <select v-model.number="contractForm.counterparty_id">
                    <option :value="0" disabled>请选择往来单位</option>
                    <option v-for="item in contractForm.counterparty_type === 'CUSTOMER' ? customers : suppliers" :key="item.id" :value="item.id">
                      {{ item.name }}
                    </option>
                  </select>
                </label>
                <label>合同含税金额<input v-model.number="contractForm.amount" type="number" min="0" step="0.01" @input="syncTaxFields(contractForm)" /></label>
                <label>税率<select v-model.number="contractForm.tax_rate" @change="syncTaxFields(contractForm)"><option v-for="item in taxRateOptions" :key="item.value" :value="item.value">{{ item.label }}</option></select></label>
                <label>合同未税金额<input v-model.number="contractForm.amount_without_tax" type="number" min="0" step="0.01" @input="syncTaxFields(contractForm, 'net')" /></label>
                <label>税额<input :value="moneyText(contractForm.tax_amount)" disabled /></label>
                <label v-if="contractForm.contract_type === 'EXPENSE'">
                  预算项
                  <select v-model.number="contractForm.budget_item_id">
                    <option :value="null" disabled>{{ projectBudgetLoading ? "正在加载预算项…" : "请选择预算项" }}</option>
                    <option v-for="item in budgetOptionsForContract" :key="item.id" :value="item.id">
                      {{ item.name }}
                    </option>
                  </select>
                </label>
                <label>签订日期<input v-model="contractForm.sign_date" type="date" /></label>
                <label>开始日期<input v-model="contractForm.start_date" type="date" /></label>
                <label>结束日期<input v-model="contractForm.end_date" type="date" /></label>
                <label>
                  状态
                  <select v-model="contractForm.status">
                    <option value="ACTIVE">执行中</option>
                    <option value="COMPLETED">已完成</option>
                    <option value="DRAFT">草稿</option>
                  </select>
                </label>
                <label class="span-2">合同说明<textarea v-model.trim="contractForm.description" rows="3" placeholder="付款或交付约定"></textarea></label>
              </div>
              <section class="contract-attachment-editor">
                <div class="section-head"><div><h3>合同附件</h3><p class="muted">新建时可先选择，保存后自动关联；单个文件最大 50MB</p></div><label class="secondary file-upload-button"><input type="file" multiple accept=".doc,.docx,.xls,.xlsx,.ppt,.pptx,.pdf,.png,.jpg,.jpeg,.webp" :disabled="contractAttachmentUploading" @change="uploadContractAttachment" />{{ contractAttachmentUploading ? '上传中…' : '＋ 选择附件' }}</label></div>
                <div v-if="pendingContractFiles.length" class="pending-attachment-list">
                  <div v-for="(file, index) in pendingContractFiles" :key="`${file.name}-${file.size}-${index}`" class="pending-attachment-row"><div><strong>{{ file.name }}</strong><small>{{ attachmentSizeText(file.size) }} · 待保存后上传</small></div><button class="text-button danger-text" type="button" @click="removePendingFile('CONTRACT', index)">移除</button></div>
                </div>
                <div v-if="editingContractId && contractAttachmentsLoading" class="attachment-save-hint">正在加载已上传附件…</div>
                <div v-else-if="editingContractId && !contractAttachments.length && !pendingContractFiles.length" class="attachment-save-hint">暂无附件，可点击右侧按钮选择</div>
                <div v-if="contractAttachments.length" class="contract-attachment-list compact-attachment-list">
                  <div v-for="attachment in contractAttachments" :key="attachment.id" class="contract-attachment-row">
                    <div class="attachment-file-icon" :class="`attachment-${attachment.preview_kind}`">{{ attachmentKindLabel(attachment.preview_kind) }}</div>
                    <div class="attachment-file-main"><strong>{{ attachment.file_name }}</strong><small>{{ attachmentSizeText(attachment.file_size) }} · {{ formatDateTime(attachment.created_at) }}</small></div>
                    <div class="table-actions"><button v-if="attachment.can_preview" class="text-button" @click="previewContractAttachment(attachment)">预览</button><button class="text-button" @click="downloadContractAttachment(attachment)">下载</button><button class="text-button danger-text" @click="deleteContractAttachment(attachment)">删除</button></div>
                  </div>
                </div>
              </section>
              <div class="form-footer">
                <button class="secondary" @click="resetContractForm">取消</button>
                <button class="secondary" @click="saveContractDraft">保存草稿</button>
                <button class="primary" @click="saveContract()">保存合同</button>
              </div>
            </section>
          </div>
          <div v-if="stageListOpen" class="modal-backdrop">
             <section class="modal-card v3-modal" role="dialog" aria-modal="true">
              <div class="modal-head">
                <div>
                  <div class="eyebrow">合同阶段</div>
                  <h2>阶段列表</h2>
                </div>
                <button class="modal-close" aria-label="关闭弹窗" @click="stageListOpen = false">×</button>
              </div>
              <div class="stage-inline-list">
                <div v-if="contractStagesLoading" class="empty">正在加载阶段…</div>
                <div v-else-if="!projectContractStages.length" class="empty">暂无阶段，请点击下方“新增阶段”。</div>
                <div v-for="stage in projectContractStages" :key="stage.id" class="stage-inline-row">
                  <div>
                    <strong>{{ stage.name }}</strong>
                    <small>{{ stage.planned_date || "未设置计划日期" }} · {{ contractTypeLabel(contractById(stage.contract_id)?.contract_type || "") }}</small>
                  </div>
                  <div>
                    <b>{{ moneyText(stage.amount) }}</b>
                    <span class="tag" :class="stage.status === 'DONE' ? 'success' : stage.status === 'PARTIAL' ? 'warning' : 'neutral'">
                      {{ stage.status === "DONE" ? "已完成" : stage.status === "PARTIAL" ? "部分完成" : "待执行" }}
                    </span>
                  </div>
                  <div class="table-actions">
                    <button class="text-button" @click="openStageForm(stage.contract_id, stage)">编辑</button>
                    <button class="text-button danger-text" @click="deleteStage(stage)">删除</button>
                  </div>
                </div>
                <button class="secondary stage-add" @click="openStageForm(stageContractId)">
                  ＋ 新增阶段
                </button>
              </div>
            </section>
          </div>
          <div v-if="stageFormOpen" class="modal-backdrop">
            <section class="modal-card v3-modal stage-form-modal" role="dialog" aria-modal="true">
              <div class="modal-head">
                <div>
                  <div class="eyebrow">合同阶段表单</div>
                  <h2>{{ editingStageId ? "编辑合同阶段" : "新增合同阶段" }}</h2>
                </div>
                <button class="modal-close" aria-label="关闭弹窗" @click="stageFormOpen = false">×</button>
              </div>
              <div class="form-grid">
                <label>阶段名称<input v-model.trim="stageForm.name" placeholder="如 设备到货款" /></label>
                <label>阶段含税金额<input v-model.number="stageForm.amount" type="number" min="0" step="0.01" @input="syncTaxFields(stageForm)" /></label>
                <label>税率<select v-model.number="stageForm.tax_rate" @change="syncTaxFields(stageForm)"><option v-for="item in taxRateOptions" :key="item.value" :value="item.value">{{ item.label }}</option></select></label>
                <label>阶段未税金额<input v-model.number="stageForm.amount_without_tax" type="number" min="0" step="0.01" @input="syncTaxFields(stageForm, 'net')" /></label>
                <label>税额<input :value="moneyText(stageForm.tax_amount)" disabled /></label>
                <label>计划日期<input v-model="stageForm.planned_date" type="date" /></label>
                <label v-if="stageContractIsExpense">付款申请时间<input v-model="stageForm.payment_applied_at" type="datetime-local" /></label>
                <label>提前提醒<input v-model.number="stageForm.remind_days_before" type="number" min="0" max="365" /></label>
                <label>排序<input v-model.number="stageForm.sort_order" type="number" min="0" /></label>
                <label class="checkbox-field"><input v-model="stageForm.reminder_paused" type="checkbox" /> 暂停提醒</label>
              </div>
              <div class="form-footer">
                <button class="secondary" @click="stageFormOpen = false">取消</button>
                <button class="primary" @click="saveStage">保存阶段</button>
              </div>
            </section>
          </div>
        </section>

        <section v-else-if="page === 'contractDetail'" class="page-view v3-ops-page contract-detail-page">
          <template v-if="selectedContract">
            <div class="page-head contract-detail-head">
              <div>
                <button class="text-button contract-back" @click="closeContractDetail">← {{ contractDetailReturnPage === 'expenseContractAnalysis' ? '返回支出合同分析' : '返回合同列表' }}</button>
                <div class="eyebrow">项目合同详情</div>
                <h1>{{ selectedContract.name }}</h1>
                <p class="muted">{{ selectedContract.contract_no }} · {{ contractTypeLabel(selectedContract.contract_type) }} · {{ selectedContract.project_name }}</p>
              </div>
              <div class="actions">
                <button v-if="canAction('contracts', 'EDIT')" class="secondary" @click="editContract(selectedContract)">编辑合同</button>
                <button v-if="canAction('contracts', 'CREATE')" class="primary" @click="openStageForm(selectedContract.id)">＋ 新增阶段</button>
              </div>
            </div>
            <div v-if="contractDetailLoading" class="card contract-detail-state"><div class="loading-spinner"></div><strong>正在加载合同详情</strong></div>
            <div v-else-if="contractDetailError" class="card contract-detail-state error-state"><strong>合同详情加载失败</strong><span class="muted">{{ contractDetailError }}</span><button class="secondary" @click="openContractDetail(selectedContract)">重新加载</button></div>
            <template v-else>
              <section class="card contract-detail-summary">
                <div class="contract-detail-summary-primary"><span>合同含税金额</span><strong>{{ moneyText(selectedContract.amount) }}</strong><small>{{ selectedContract.contract_type === 'INCOME' ? '收入合同' : '支出合同' }}</small></div>
                <div class="contract-detail-summary-primary"><span>合同未税金额</span><strong>{{ moneyText(selectedContract.amount_without_tax) }}</strong><small>{{ taxRateText(selectedContract.tax_rate) }} · 税额 {{ moneyText(selectedContract.tax_amount) }}</small></div>
                <div><span>结算率</span><strong>{{ selectedContract.settlement_rate === null || selectedContract.settlement_rate === undefined ? '暂无' : formatProjectDays(selectedContract.settlement_rate) + '%' }}</strong><small>{{ selectedContract.settled_document_count || 0 }} 笔已确认{{ selectedContract.contract_type === 'INCOME' ? '收款' : '付款' }}</small></div>
                <div><span>{{ selectedContract.contract_type === 'INCOME' ? '已收' : '已付' }}</span><strong>{{ moneyText(selectedContract.settled_amount) }}</strong><small>已审批确认</small></div>
                <div><span>{{ selectedContract.contract_type === 'INCOME' ? '待收' : '待付' }}</span><strong :class="selectedContract.amount - selectedContract.settled_amount > 0 ? 'warning-number' : 'positive-number'">{{ moneyText(Math.max(selectedContract.amount - selectedContract.settled_amount, 0)) }}</strong><small>尚未确认</small></div>
                <div><span>阶段数</span><strong>{{ contractDetailStages.length }}</strong><small>已配置计划</small></div>
                <div><span>单据数</span><strong>{{ selectedContract.settled_document_count || 0 }}</strong><small>已确认{{ selectedContract.contract_type === 'INCOME' ? '收款' : '付款' }}</small></div>
              </section>
              <section class="card contract-detail-info">
                <div class="section-head"><div><h2>合同信息</h2><p class="muted">合同主数据和履约对象</p></div><span class="tag" :class="contractStatusClass(selectedContract.status)">{{ contractStatusLabel(selectedContract.status) }}</span></div>
                <div class="contract-info-grid">
                  <div><span>合同名称</span><strong>{{ selectedContract.name }}</strong></div>
                  <div><span>合同编号</span><strong>{{ selectedContract.contract_no }}</strong></div>
                  <div><span>所属项目</span><strong>{{ selectedContract.project_name }}</strong></div>
                  <div><span>{{ selectedContract.counterparty_type === 'CUSTOMER' ? '客户' : '供应商' }}</span><strong>{{ selectedContract.counterparty_name }}</strong></div>
                  <div><span>签订日期</span><strong>{{ selectedContract.sign_date || '未设置' }}</strong></div>
                  <div><span>履约期间</span><strong>{{ selectedContract.start_date || '未设置' }} 至 {{ selectedContract.end_date || '未设置' }}</strong></div>
                </div>
              </section>
              <section class="card contract-detail-stages">
                <div class="section-head"><div><h2>阶段详情</h2><p class="muted">收付款计划、结算进度和关联单据一览</p></div><span class="muted">共 {{ contractDetailStages.length }} 个阶段</span></div>
                <div v-if="!contractDetailStages.length" class="empty contract-detail-empty"><strong>暂无合同阶段</strong><span class="muted">点击右上角“新增阶段”建立收付款计划</span></div>
                <div v-else class="contract-detail-stage-list">
                  <div class="contract-detail-stage-head"><span>阶段</span><span>计划日期</span><span>计划含税金额</span><span>已{{ selectedContract.contract_type === 'INCOME' ? '收' : '付' }}</span><span>未{{ selectedContract.contract_type === 'INCOME' ? '收' : '付' }}</span><span>结算率</span><span>{{ selectedContract.contract_type === 'INCOME' ? '收款' : '付款' }}单</span><span>状态</span><span>操作</span></div>
                  <div v-for="stage in contractDetailStages" :key="stage.id" class="contract-detail-stage-row">
                    <div><strong>{{ stage.name }}</strong><small>第 {{ stage.sort_order + 1 }} 阶段 · 提前 {{ stage.remind_days_before || 0 }} 天提醒</small><template v-if="selectedContract.contract_type === 'EXPENSE'"><small>付款申请：{{ stage.payment_applied_at ? formatDateTime(stage.payment_applied_at) : '未填写' }}</small><small>最后审批：{{ stage.latest_approval_completed_at ? formatDateTime(stage.latest_approval_completed_at) : '—' }}</small></template></div>
                    <span class="stage-cell-date">{{ stage.planned_date || '未排期' }}</span>
                    <strong class="stage-cell-planned">{{ moneyText(stage.amount) }}</strong>
                    <span class="stage-cell-settled">{{ moneyText(stage.settled_amount) }}</span>
                    <strong class="stage-cell-remaining" :class="(stage.remaining_amount || 0) > 0 ? 'warning-number' : 'positive-number'">{{ moneyText(stage.remaining_amount) }}</strong>
                    <span class="stage-cell-rate">{{ stage.settlement_rate === null || stage.settlement_rate === undefined ? '暂无' : formatProjectDays(stage.settlement_rate) + '%' }}</span>
                    <span class="stage-cell-docs">{{ stage.settled_document_count || 0 }} 笔</span>
                    <span class="stage-cell-status"><span class="tag" :class="stage.status === 'DONE' ? 'success' : stage.status === 'PARTIAL' ? 'warning' : stage.status === 'CANCELLED' ? 'danger' : 'neutral'">{{ stage.status === 'DONE' ? '已完成' : stage.status === 'PARTIAL' ? '部分完成' : stage.status === 'CANCELLED' ? '已取消' : '待执行' }}</span></span>
                    <div class="table-actions"><button class="text-button" @click="openStageForm(selectedContract.id, stage)">编辑</button><button class="text-button danger-text" @click="deleteStage(stage)">删除</button></div>
                  </div>
                </div>
              </section>
              <section v-if="selectedContract.description" class="card contract-detail-description"><div class="section-head"><h2>合同说明</h2></div><p>{{ selectedContract.description }}</p></section>
              <section class="card contract-attachments-card">
                <div class="section-head">
                  <div><h2>合同附件</h2><p class="muted">支持文档、表格、演示文稿、PDF 文件和图片</p></div>
                  <span class="muted">{{ contractAttachments.length }} 个文件</span>
                </div>
                <div v-if="contractAttachmentsLoading" class="empty attachment-empty">正在加载附件…</div>
                <div v-else-if="!contractAttachments.length" class="empty attachment-empty">暂无合同附件</div>
                <div v-else class="contract-attachment-list">
                  <div v-for="attachment in contractAttachments" :key="attachment.id" class="contract-attachment-row">
                    <div class="attachment-file-icon" :class="`attachment-${attachment.preview_kind}`">{{ attachmentKindLabel(attachment.preview_kind) }}</div>
                    <div class="attachment-file-main"><strong>{{ attachment.file_name }}</strong><small>{{ attachmentSizeText(attachment.file_size) }} · {{ attachment.uploaded_by_name }} · {{ formatDateTime(attachment.created_at) }}</small></div>
                    <span class="tag neutral">{{ attachment.can_preview ? '可预览' : '仅下载' }}</span>
                    <div class="table-actions"><button v-if="attachment.can_preview" class="text-button" @click="previewContractAttachment(attachment)">预览</button><button class="text-button" @click="downloadContractAttachment(attachment)">下载</button><button v-if="canAction('contracts', 'DELETE')" class="text-button danger-text" @click="deleteContractAttachment(attachment)">删除</button></div>
                  </div>
                </div>
              </section>
            </template>
          </template>
          <section v-else class="card empty"><h2>未选择合同</h2><button class="primary" @click="go('projectContracts')">返回合同列表</button></section>
          <div v-if="contractFormOpen" class="modal-backdrop">
            <section class="modal-card v3-modal" role="dialog" aria-modal="true">
              <div class="modal-head"><div><div class="eyebrow">合同表单</div><h2>{{ editingContractId ? '编辑合同' : '新增合同' }}</h2></div><button class="modal-close" aria-label="关闭弹窗" @click="resetContractForm">×</button></div>
              <div class="form-grid">
                <label>合同编号<input v-model.trim="contractForm.contract_no" placeholder="例如：合同编号-2026-001" /></label>
                <label>合同名称<input v-model.trim="contractForm.name" placeholder="请输入合同名称" /></label>
                <div class="contract-project-field"><label>所属项目<select v-model.number="contractForm.project_id"><option :value="0" disabled>{{ contractProjectsLoading && !contractProjectOptions.length ? '正在加载项目…' : '请选择项目' }}</option><option v-for="item in contractProjectOptions" :key="item.id" :value="item.id">{{ item.name }}</option></select></label><button v-if="contractProjectsError" type="button" class="text-button" @click="refreshContractProjectOptions">项目加载失败，重新加载</button></div>
                <label>合同类型<select v-model="contractForm.contract_type"><option value="INCOME">收入合同</option><option value="EXPENSE">支出合同</option></select></label>
                <label>往来单位类型<select v-model="contractForm.counterparty_type" @change="contractForm.counterparty_id = 0"><option value="CUSTOMER">客户</option><option value="SUPPLIER">供应商</option></select></label>
                <label>往来单位<select v-model.number="contractForm.counterparty_id"><option :value="0" disabled>请选择往来单位</option><option v-for="item in contractForm.counterparty_type === 'CUSTOMER' ? customers : suppliers" :key="item.id" :value="item.id">{{ item.name }}</option></select></label>
                <label>合同含税金额<input v-model.number="contractForm.amount" type="number" min="0" step="0.01" @input="syncTaxFields(contractForm)" /></label>
                <label>税率<select v-model.number="contractForm.tax_rate" @change="syncTaxFields(contractForm)"><option v-for="item in taxRateOptions" :key="item.value" :value="item.value">{{ item.label }}</option></select></label>
                <label>合同未税金额<input v-model.number="contractForm.amount_without_tax" type="number" min="0" step="0.01" @input="syncTaxFields(contractForm, 'net')" /></label>
                <label>税额<input :value="moneyText(contractForm.tax_amount)" disabled /></label>
                <label v-if="contractForm.contract_type === 'EXPENSE'">预算项<select v-model.number="contractForm.budget_item_id"><option :value="null" disabled>{{ projectBudgetLoading ? "正在加载预算项…" : "请选择预算项" }}</option><option v-for="item in budgetOptionsForContract" :key="item.id" :value="item.id">{{ item.name }}</option></select></label>
                <label>签订日期<input v-model="contractForm.sign_date" type="date" /></label>
                <label>开始日期<input v-model="contractForm.start_date" type="date" /></label>
                <label>结束日期<input v-model="contractForm.end_date" type="date" /></label>
                <label>状态<select v-model="contractForm.status"><option value="ACTIVE">执行中</option><option value="COMPLETED">已完成</option><option value="DRAFT">草稿</option></select></label>
                <label class="span-2">合同说明<textarea v-model.trim="contractForm.description" rows="3" placeholder="付款或交付约定"></textarea></label>
              </div>
              <section class="contract-attachment-editor">
                <div class="section-head"><div><h3>合同附件</h3><p class="muted">新建时可先选择，保存后自动关联；单个文件最大 50MB</p></div><label class="secondary file-upload-button"><input type="file" multiple accept=".doc,.docx,.xls,.xlsx,.ppt,.pptx,.pdf,.png,.jpg,.jpeg,.webp" :disabled="contractAttachmentUploading" @change="uploadContractAttachment" />{{ contractAttachmentUploading ? '上传中…' : '＋ 选择附件' }}</label></div>
                <div v-if="pendingContractFiles.length" class="pending-attachment-list">
                  <div v-for="(file, index) in pendingContractFiles" :key="`${file.name}-${file.size}-${index}`" class="pending-attachment-row"><div><strong>{{ file.name }}</strong><small>{{ attachmentSizeText(file.size) }} · 待保存后上传</small></div><button class="text-button danger-text" type="button" @click="removePendingFile('CONTRACT', index)">移除</button></div>
                </div>
                <div v-if="editingContractId && contractAttachmentsLoading" class="attachment-save-hint">正在加载已上传附件…</div>
                <div v-else-if="editingContractId && !contractAttachments.length && !pendingContractFiles.length" class="attachment-save-hint">暂无附件，可点击右侧按钮选择</div>
                <div v-if="contractAttachments.length" class="contract-attachment-list compact-attachment-list">
                  <div v-for="attachment in contractAttachments" :key="attachment.id" class="contract-attachment-row">
                    <div class="attachment-file-icon" :class="`attachment-${attachment.preview_kind}`">{{ attachmentKindLabel(attachment.preview_kind) }}</div>
                    <div class="attachment-file-main"><strong>{{ attachment.file_name }}</strong><small>{{ attachmentSizeText(attachment.file_size) }} · {{ formatDateTime(attachment.created_at) }}</small></div>
                    <div class="table-actions"><button v-if="attachment.can_preview" class="text-button" @click="previewContractAttachment(attachment)">预览</button><button class="text-button" @click="downloadContractAttachment(attachment)">下载</button><button class="text-button danger-text" @click="deleteContractAttachment(attachment)">删除</button></div>
                  </div>
                </div>
              </section>
              <div class="form-footer"><button class="secondary" @click="resetContractForm">取消</button><button class="secondary" @click="saveContractDraft">保存草稿</button><button class="primary" @click="saveContract()">保存合同</button></div>
            </section>
          </div>
          <div v-if="stageFormOpen" class="modal-backdrop">
            <section class="modal-card v3-modal stage-form-modal" role="dialog" aria-modal="true">
              <div class="modal-head"><div><div class="eyebrow">合同阶段表单</div><h2>{{ editingStageId ? '编辑合同阶段' : '新增合同阶段' }}</h2></div><button class="modal-close" aria-label="关闭弹窗" @click="stageFormOpen = false">×</button></div>
              <div class="form-grid"><label>阶段名称<input v-model.trim="stageForm.name" placeholder="如 设备到货款" /></label><label>阶段含税金额<input v-model.number="stageForm.amount" type="number" min="0" step="0.01" @input="syncTaxFields(stageForm)" /></label><label>税率<select v-model.number="stageForm.tax_rate" @change="syncTaxFields(stageForm)"><option v-for="item in taxRateOptions" :key="item.value" :value="item.value">{{ item.label }}</option></select></label><label>阶段未税金额<input v-model.number="stageForm.amount_without_tax" type="number" min="0" step="0.01" @input="syncTaxFields(stageForm, 'net')" /></label><label>税额<input :value="moneyText(stageForm.tax_amount)" disabled /></label><label>计划日期<input v-model="stageForm.planned_date" type="date" /></label><label v-if="stageContractIsExpense">付款申请时间<input v-model="stageForm.payment_applied_at" type="datetime-local" /></label><label>提前提醒<input v-model.number="stageForm.remind_days_before" type="number" min="0" max="365" /></label><label>排序<input v-model.number="stageForm.sort_order" type="number" min="0" /></label><label class="checkbox-field"><input v-model="stageForm.reminder_paused" type="checkbox" /> 暂停提醒</label></div>
              <div class="form-footer"><button class="secondary" @click="stageFormOpen = false">取消</button><button class="primary" @click="saveStage">保存阶段</button></div>
            </section>
          </div>
        </section>

        <section v-else-if="page === 'projectReceipts'" class="page-view v3-ops-page">
          <div class="page-head">
            <div>
              <div class="eyebrow">合同收款</div>
              <h1>合同收款</h1>
              <p class="muted">合同收款单提交后由收款复核岗位或具备收付款复核权限的人员确认入账。</p>
            </div>
            <div class="actions">
              <button class="primary" @click="openReceiptForm()">＋ 新增合同收款单</button>
            </div>
          </div>
          <div class="v3-tabs" role="tablist" aria-label="合同收款单范围">
            <button type="button" :class="{ active: receiptTab === 'pending' }" @click="receiptTab = 'pending'">待我审批</button>
            <button type="button" :class="{ active: receiptTab === 'all' }" @click="receiptTab = 'all'">全部单据</button>
          </div>
          <section class="card v3-filter-card">
            <div class="v3-filters">
              <label>
                项目
                <select v-model.number="receiptFilterProject">
                  <option :value="0">全部项目</option>
                  <option v-for="item in projects" :key="item.id" :value="item.id">
                    {{ item.name }}
                  </option>
                </select>
              </label>
              <label>
                状态
                <select v-model="receiptFilterStatus">
                  <option value="">全部状态</option>
                  <option value="PENDING">待出纳审批</option>
                  <option value="APPROVED">已确认</option>
                  <option value="REJECTED">已驳回</option>
                  <option value="REVERSED">已冲销</option>
                </select>
              </label>
              <label>
                收入合同
                <select v-model.number="receiptFilterContract">
                  <option :value="0">全部合同</option>
                  <option v-for="item in incomeContractOptions" :key="item.id" :value="item.id">{{ item.name }}</option>
                </select>
              </label>
              <label>开始日期<input v-model="receiptFilterStart" type="date" /></label>
              <label>结束日期<input v-model="receiptFilterEnd" type="date" /></label>
              <label class="span-2">关键词<input v-model.trim="receiptFilterKeyword" type="search" placeholder="单号、合同或付款方" @keyup.enter="refreshReceipts" /></label>
              <div class="v3-filter-actions">
                <button class="primary" @click="refreshReceipts">查询</button>
                <button class="secondary" @click="receiptFilterProject = 0; receiptFilterContract = 0; receiptFilterStatus = ''; receiptFilterStart = ''; receiptFilterEnd = ''; receiptFilterKeyword = ''; refreshReceipts()">重置</button>
              </div>
            </div>
          </section>
          <section class="card">
            <div class="section-head">
              <div>
                <h2>合同收款单列表</h2>
                <p class="muted">共 {{ visibleReceipts.length }} 张合同收款单</p>
              </div>
            </div>
            <div v-if="receiptsLoading" class="empty">正在加载合同收款单…</div>
            <div v-else-if="!visibleReceipts.length" class="empty">当前范围暂无合同收款单。</div>
            <div v-else class="table-wrap">
              <table class="v3-ops-table">
                <thead>
                  <tr>
                    <th>合同收款单号</th>
                    <th>项目 / 合同</th>
                    <th>阶段</th>
                    <th>含税金额</th>
                    <th>收款日期</th>
                    <th>付款方</th>
                    <th>状态</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in visibleReceipts" :key="item.id">
                    <td><button class="text-button" @click="openReceiptApproval(item)"><strong>{{ item.receipt_no }}</strong></button></td>
                    <td><strong>{{ item.project_name }}</strong><small>{{ item.contract_name }}</small></td>
                    <td>{{ item.stage_name || "未关联阶段" }}</td>
                    <td>{{ moneyText(item.amount) }}</td>
                    <td>{{ item.receipt_date }}</td>
                    <td>{{ item.payer_name }}</td>
                    <td><span class="tag" :class="cashStatusClass(item.status)">{{ cashStatusLabel(item.status) }}</span></td>
                    <td>
                      <div class="table-actions">
                        <button class="text-button" @click="openReceiptApproval(item)">查看</button>
                        <button v-if="item.can_withdraw" class="text-button danger-text" @click="withdrawReceipt(item)">撤回</button>
                        <button v-if="item.status === 'PENDING' && canAction('cash_approval', 'APPROVE')" class="text-button" @click="approveReceipt(item)">通过</button>
                        <button v-if="item.status === 'PENDING' && canAction('cash_approval', 'APPROVE')" class="text-button danger-text" @click="rejectReceipt(item)">驳回</button>
                        <button v-if="item.status === 'APPROVED' && canAction('cash_approval', 'APPROVE')" class="text-button" @click="reverseReceipt(item)">冲销</button>
                        <button v-if="['DRAFT', 'REJECTED'].includes(item.status)" class="text-button" @click="openReceiptForm(item)">编辑</button>
                        <button v-if="['DRAFT', 'REJECTED'].includes(item.status)" class="text-button danger-text" @click="deleteReceipt(item)">删除</button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
           <div v-if="receiptFormOpen" class="modal-backdrop">
             <section class="modal-card v3-modal cash-document-modal" role="dialog" aria-modal="true">
              <div class="modal-head">
                <div>
                  <div class="eyebrow">合同收款表单</div>
                  <h2>{{ editingReceiptId ? "编辑合同收款单" : "新增合同收款单" }}</h2>
                </div>
                <button class="modal-close" aria-label="关闭弹窗" @click="resetReceiptForm">×</button>
              </div>
              <div class="form-grid">
                <label>
                  收入合同
                  <select v-model.number="receiptForm.contract_id" @change="receiptForm.stage_id = null; receiptForm.contract_id && loadContractStages(receiptForm.contract_id); applyReceiptContractDefaults()">
                    <option :value="0" disabled>{{ incomeContractsLoading ? "正在加载收入合同…" : incomeContracts.length ? "请选择收入合同" : "暂无可用收入合同" }}</option>
                    <option v-for="item in incomeContracts" :key="item.id" :value="item.id">
                      {{ item.name }} · {{ item.counterparty_name }}
                    </option>
                  </select>
                </label>
                <label>
                  收款阶段
                  <select v-model="receiptForm.stage_id" @change="applyReceiptStageDefaults">
              <option :value="null" disabled>请选择收款阶段</option>
                    <option v-for="item in stageOptionsFor(receiptForm.contract_id)" :key="item.id" :value="item.id">
                      {{ item.name }} · {{ moneyText(item.amount) }}
                    </option>
                  </select>
                  <small v-if="receiptSelectedStage" class="form-helper">
                    计划 {{ moneyText(receiptSelectedStage.amount) }} · 已收 {{ moneyText(receiptSelectedStage.settled_amount) }} · 剩余 {{ moneyText(receiptStageRemaining) }}
                  </small>
                </label>
                <label>收款含税金额<input v-model.number="receiptForm.amount" type="number" min="0.01" step="0.01" @input="syncTaxFields(receiptForm)" /></label>
                <label>税率<select v-model.number="receiptForm.tax_rate" @change="syncTaxFields(receiptForm)"><option v-for="item in taxRateOptions" :key="item.value" :value="item.value">{{ item.label }}</option></select></label>
                <label>收款未税金额<input v-model.number="receiptForm.amount_without_tax" type="number" min="0" step="0.01" @input="syncTaxFields(receiptForm, 'net')" /></label>
                <label>税额<input :value="moneyText(receiptForm.tax_amount)" disabled /></label>
                <label>收款日期<input v-model="receiptForm.receipt_date" type="date" /></label>
                <label>付款方名称<input v-model.trim="receiptForm.payer_name" placeholder="从客户带出后可修改" /></label>
                <label>付款银行<input v-model.trim="receiptForm.payer_bank_name" /></label>
                <label>付款账号<input v-model.trim="receiptForm.payer_bank_account" /></label>
                <label class="span-2">备注<textarea v-model.trim="receiptForm.comment" rows="3"></textarea></label>
              </div>
              <section class="contract-attachment-editor cash-attachment-editor">
                <div class="section-head"><div><h3>单据附件</h3><p class="muted">新建时可先选择，保存后自动关联；单个文件最大 50MB</p></div><label class="secondary file-upload-button"><input type="file" multiple accept=".doc,.docx,.xls,.xlsx,.ppt,.pptx,.pdf,.png,.jpg,.jpeg,.webp" :disabled="cashAttachmentUploading === 'RECEIPT'" @change="uploadCashAttachment($event, 'RECEIPT')" />{{ cashAttachmentUploading === 'RECEIPT' ? '上传中…' : '＋ 选择附件' }}</label></div>
                <div v-if="pendingReceiptFiles.length" class="pending-attachment-list">
                  <div v-for="(file, index) in pendingReceiptFiles" :key="`${file.name}-${file.size}-${index}`" class="pending-attachment-row"><div><strong>{{ file.name }}</strong><small>{{ attachmentSizeText(file.size) }} · 待保存后上传</small></div><button class="text-button danger-text" type="button" @click="removePendingFile('RECEIPT', index)">移除</button></div>
                </div>
                <div v-if="editingReceiptId && receiptAttachmentsLoading" class="attachment-save-hint">正在加载已上传附件…</div>
                <div v-else-if="editingReceiptId && !receiptAttachments.length && !pendingReceiptFiles.length" class="attachment-save-hint">暂无附件，可点击右侧按钮选择</div>
                <div v-if="receiptAttachments.length" class="contract-attachment-list compact-attachment-list">
                  <div v-for="attachment in receiptAttachments" :key="attachment.id" class="contract-attachment-row">
                    <div class="attachment-file-icon" :class="`attachment-${attachment.preview_kind}`">{{ attachmentKindLabel(attachment.preview_kind) }}</div>
                    <div class="attachment-file-main"><strong>{{ attachment.file_name }}</strong><small>{{ attachmentSizeText(attachment.file_size) }} · {{ formatDateTime(attachment.created_at) }}</small></div>
                    <div class="table-actions"><button v-if="attachment.can_preview" class="text-button" @click="previewContractAttachment(attachment)">预览</button><button class="text-button" @click="downloadContractAttachment(attachment)">下载</button><button class="text-button danger-text" @click="deleteContractAttachment(attachment)">删除</button></div>
                  </div>
                </div>
              </section>
              <div class="form-footer">
                <button class="secondary" @click="resetReceiptForm">取消</button>
                <button class="primary" @click="saveReceipt">提交合同收款单</button>
              </div>
            </section>
          </div>
        </section>

        <section v-else-if="page === 'receiptDetail'" class="page-view narrow">
          <div class="page-head">
            <div>
              <div class="eyebrow">合同收款详情 / {{ selectedReceipt?.receipt_no }}</div>
              <h1>合同收款单详情</h1>
              <p class="muted">提交时间：{{ formatDateTime(selectedReceipt?.submitted_at) || "未记录" }}</p>
            </div>
            <div class="actions">
              <span v-if="selectedReceipt" class="tag" :class="cashStatusClass(selectedReceipt.status)">{{ cashStatusLabel(selectedReceipt.status) }}</span>
              <button v-if="selectedReceipt?.can_withdraw" class="secondary danger-button" @click="withdrawReceipt(selectedReceipt)">撤回</button>
              <button class="secondary" @click="go('projectReceipts')">返回合同收款</button>
            </div>
          </div>
          <section v-if="selectedReceipt" class="two-columns">
            <section class="card">
              <h2>收款信息</h2>
              <div class="detail-grid">
                <div><small>合同收款单号</small><strong>{{ selectedReceipt.receipt_no }}</strong></div>
                <div><small>收款日期</small><strong>{{ selectedReceipt.receipt_date }}</strong></div>
                <div><small>项目</small><button class="detail-link" @click="openProjectDetail({ id: selectedReceipt.project_id } as Project)">{{ selectedReceipt.project_name }}</button></div>
                <div><small>收入合同</small><button class="detail-link" @click="openContractDetail({ id: selectedReceipt.contract_id } as ProjectContract)">{{ selectedReceipt.contract_name }}</button><small>{{ selectedReceipt.contract_no || "—" }}</small></div>
                <div><small>客户</small><strong>{{ selectedReceipt.counterparty_name || "—" }}</strong></div>
                <div><small>收款阶段</small><strong>{{ selectedReceipt.stage_name || "未关联阶段" }}</strong></div>
                <div><small>收款含税金额</small><strong>{{ moneyText(selectedReceipt.amount) }}</strong></div>
                <div><small>收款未税金额</small><strong>{{ moneyText(selectedReceipt.amount_without_tax) }}</strong></div>
                <div><small>税率 / 税额</small><strong>{{ taxRateText(selectedReceipt.tax_rate) }} · {{ moneyText(selectedReceipt.tax_amount) }}</strong></div>
                <div><small>阶段计划金额</small><strong>{{ selectedReceipt.stage_planned_amount === null || selectedReceipt.stage_planned_amount === undefined ? "—" : moneyText(selectedReceipt.stage_planned_amount) }}</strong></div>
                <div><small>阶段已收</small><strong>{{ selectedReceipt.stage_settled_amount === null || selectedReceipt.stage_settled_amount === undefined ? "—" : moneyText(selectedReceipt.stage_settled_amount) }}</strong></div>
                <div><small>阶段剩余应收</small><strong>{{ selectedReceipt.stage_remaining_amount === null || selectedReceipt.stage_remaining_amount === undefined ? "—" : moneyText(selectedReceipt.stage_remaining_amount) }}</strong></div>
                <div><small>阶段结算率</small><strong>{{ selectedReceipt.stage_settlement_rate === null || selectedReceipt.stage_settlement_rate === undefined ? "—" : selectedReceipt.stage_settlement_rate + "%" }}</strong></div>
                <div><small>付款方</small><strong>{{ selectedReceipt.payer_name }}</strong></div>
                <div><small>付款银行</small><strong>{{ selectedReceipt.payer_bank_name || "未填写" }}</strong></div>
                <div><small>付款账号</small><strong>{{ selectedReceipt.payer_bank_account || "未填写" }}</strong></div>
                <div class="full"><small>备注</small><strong>{{ selectedReceipt.comment || "无" }}</strong></div>
              </div>
              <div v-if="selectedReceipt.status === 'PENDING' && canAction('cash_approval', 'APPROVE')" class="cash-approval-confirm">
                <strong>审批前确认</strong>
                <span>通过后将计入项目收入，并按本阶段含税金额核减应收。</span>
              </div>
              <div v-if="selectedReceipt.status === 'PENDING' && canAction('cash_approval', 'APPROVE')" class="actions">
                <button class="primary success-button" @click="approveReceipt(selectedReceipt)">通过</button>
                <button class="secondary danger-button" @click="rejectReceipt(selectedReceipt)">驳回</button>
              </div>
              <div v-if="selectedReceipt.status === 'REJECTED'" class="notice error"><strong>驳回意见</strong><span>{{ selectedReceipt.comment || "未填写" }}</span></div>
            </section>
            <section class="card">
              <h2>审批信息</h2>
              <div class="timeline">
                <template v-if="selectedReceipt.approval_timeline?.length">
                  <div v-for="entry in selectedReceipt.approval_timeline" :key="`${entry.occurred_at}-${entry.event}`"><b>{{ approvalTimelineEventLabel(entry.event) }} · {{ entry.actor_name }}</b><small>{{ formatDateTime(entry.occurred_at) }}<span v-if="entry.status"> · {{ cashStatusLabel(entry.status) }}</span></small><small v-if="entry.comment">{{ entry.comment }}</small></div>
                </template>
                <template v-else>
                  <div><b>{{ selectedReceipt.submitted_by_name || "申请人" }} 提交合同收款单</b><small>{{ formatDateTime(selectedReceipt.submitted_at) || "未记录" }}</small></div>
                  <div><b>{{ selectedReceipt.status === "PENDING" ? "等待出纳审批" : selectedReceipt.status === "APPROVED" ? `审批通过 · ${selectedReceipt.approved_by_name || "出纳"}` : selectedReceipt.status === "REJECTED" ? `已驳回 · ${selectedReceipt.approved_by_name || "出纳"}` : "已冲销" }}</b><small>{{ formatDateTime(selectedReceipt.approved_at) || "待处理" }}</small></div>
                </template>
              </div>
            </section>
           </section>
           <section v-if="selectedReceipt" class="card contract-attachments-card cash-detail-attachments">
             <div class="section-head"><div><h2>单据附件</h2><p class="muted">审批时可查看合同、发票或回单等材料</p></div><span class="muted">{{ receiptAttachments.length }} 个文件</span></div>
             <div v-if="receiptAttachmentsLoading" class="empty attachment-empty">正在加载附件…</div>
             <div v-else-if="!receiptAttachments.length" class="empty attachment-empty">暂无单据附件</div>
             <div v-else class="contract-attachment-list">
               <div v-for="attachment in receiptAttachments" :key="attachment.id" class="contract-attachment-row">
                 <div class="attachment-file-icon" :class="`attachment-${attachment.preview_kind}`">{{ attachmentKindLabel(attachment.preview_kind) }}</div>
                 <div class="attachment-file-main"><strong>{{ attachment.file_name }}</strong><small>{{ attachmentSizeText(attachment.file_size) }} · {{ formatDateTime(attachment.created_at) }}</small></div>
                 <div class="table-actions"><button v-if="attachment.can_preview" class="text-button" @click="previewContractAttachment(attachment)">预览</button><button class="text-button" @click="downloadContractAttachment(attachment)">下载</button></div>
               </div>
             </div>
           </section>
           <section v-else class="card empty"><h2>合同收款单不存在</h2><button class="primary" @click="go('projectReceipts')">返回合同收款</button></section>
        </section>

        <section v-else-if="page === 'projectPayments'" class="page-view v3-ops-page">
          <div class="page-head">
            <div>
              <div class="eyebrow">合同付款</div>
              <h1>合同付款</h1>
              <p class="muted">合同付款单按项目审批、经营、上级、财务和出纳七级流程流转，出纳末节点确认后计入已付。</p>
            </div>
            <div class="actions">
              <button class="primary" @click="openPaymentForm()">＋ 新增合同付款单</button>
            </div>
          </div>
          <div class="v3-tabs" role="tablist" aria-label="合同付款单范围">
            <button type="button" :class="{ active: paymentTab === 'pending' }" @click="paymentTab = 'pending'">待我复核</button>
            <button type="button" :class="{ active: paymentTab === 'all' }" @click="paymentTab = 'all'">全部单据</button>
          </div>
          <section class="card v3-filter-card">
            <div class="v3-filters">
              <label>
                项目
                <select v-model.number="paymentFilterProject">
                  <option :value="0">全部项目</option>
                  <option v-for="item in projects" :key="item.id" :value="item.id">
                    {{ item.name }}
                  </option>
                </select>
              </label>
              <label>
                状态
                <select v-model="paymentFilterStatus">
                  <option value="">全部状态</option>
                  <option value="DRAFT">草稿</option>
                  <option value="PENDING_REVIEW">待复核</option>
                  <option value="PENDING_APPROVAL">待复核（历史）</option>
                  <option value="PENDING">待复核（历史）</option>
                  <option value="APPROVED">已确认</option>
                  <option value="REJECTED">已驳回</option>
                  <option value="REVERSED">已冲销</option>
                </select>
              </label>
              <label>
                支出合同
                <select v-model.number="paymentFilterContract">
                  <option :value="0">全部合同</option>
                  <option v-for="item in expenseContractOptions" :key="item.id" :value="item.id">{{ item.name }}</option>
                </select>
              </label>
              <label>开始日期<input v-model="paymentFilterStart" type="date" /></label>
              <label>结束日期<input v-model="paymentFilterEnd" type="date" /></label>
              <label class="span-2">关键词<input v-model.trim="paymentFilterKeyword" type="search" placeholder="单号、合同或收款方" @keyup.enter="refreshPayments" /></label>
              <div class="v3-filter-actions">
                <button class="primary" @click="refreshPayments">查询</button>
                <button class="secondary" @click="paymentFilterProject = 0; paymentFilterContract = 0; paymentFilterStatus = ''; paymentFilterStart = ''; paymentFilterEnd = ''; paymentFilterKeyword = ''; refreshPayments()">重置</button>
              </div>
            </div>
          </section>
          <section class="card">
            <div class="section-head">
              <div>
                <h2>合同付款单列表</h2>
                <p class="muted">共 {{ visiblePayments.length }} 张合同付款单</p>
              </div>
            </div>
            <div v-if="paymentsLoading" class="empty">正在加载合同付款单…</div>
            <div v-else-if="!visiblePayments.length" class="empty">当前范围暂无合同付款单。</div>
            <div v-else class="table-wrap">
              <table class="v3-ops-table">
                <thead>
                  <tr>
                    <th>合同付款单号</th>
                    <th>项目 / 合同</th>
                    <th>阶段</th>
                    <th>含税金额</th>
                    <th>付款日期</th>
                    <th>收款方</th>
                    <th>状态</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in visiblePayments" :key="item.id">
                    <td><button class="text-button" @click="openPaymentApproval(item)"><strong>{{ item.payment_no }}</strong></button></td>
                    <td><strong>{{ item.project_name }}</strong><small>{{ item.contract_name }}</small></td>
                    <td>{{ item.stage_name || "未关联阶段" }}</td>
                    <td>{{ moneyText(item.amount) }}</td>
                    <td>{{ item.payment_date }}</td>
                    <td>{{ item.payee_name }}</td>
                    <td><span class="tag" :class="cashStatusClass(item.status)">{{ cashStatusLabel(item.status) }}</span></td>
                    <td>
                      <div class="table-actions">
                        <button class="text-button" @click="openPaymentApproval(item)">查看</button>
                        <button v-if="item.can_withdraw" class="text-button danger-text" @click="withdrawPayment(item)">撤回</button>
                        <button v-if="item.can_approve" class="text-button" @click="approvePayment(item)">{{ item.current_node_name === '出纳支付' || !item.current_workflow_instance_id ? '确认支付' : '通过' }}</button>
                        <button v-if="item.can_approve" class="text-button danger-text" @click="rejectPayment(item)">驳回</button>
                        <button v-if="item.status === 'APPROVED' && canAction('cash_approval', 'APPROVE')" class="text-button" @click="reversePayment(item)">冲销</button>
                        <button v-if="['DRAFT', 'REJECTED'].includes(item.status)" class="text-button" @click="openPaymentForm(item)">编辑</button>
                        <button v-if="['DRAFT', 'REJECTED'].includes(item.status)" class="text-button danger-text" @click="deletePayment(item)">删除</button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
           <div v-if="paymentFormOpen" class="modal-backdrop">
             <section class="modal-card v3-modal cash-document-modal" role="dialog" aria-modal="true">
              <div class="modal-head">
                <div>
                  <div class="eyebrow">合同付款表单</div>
                  <h2>{{ editingPaymentId ? "编辑合同付款单" : "新增合同付款单" }}</h2>
                </div>
                <button class="modal-close" aria-label="关闭弹窗" @click="resetPaymentForm">×</button>
              </div>
              <div class="form-grid">
                <label>
                  支出合同
                  <select v-model.number="paymentForm.contract_id" @change="paymentForm.stage_id = null; paymentForm.contract_id && loadContractStages(paymentForm.contract_id); applyPaymentContractDefaults()">
                    <option :value="0" disabled>{{ expenseContractsLoading ? "正在加载支出合同…" : expenseContracts.length ? "请选择支出合同" : "暂无可用支出合同" }}</option>
                    <option v-for="item in expenseContracts" :key="item.id" :value="item.id">
                      {{ item.name }} · {{ item.counterparty_name }}
                    </option>
                  </select>
                </label>
                <label>
                  付款阶段
                  <select v-model="paymentForm.stage_id" @change="applyPaymentStageDefaults">
                    <option :value="null" disabled>请选择付款阶段</option>
                    <option v-for="item in stageOptionsFor(paymentForm.contract_id)" :key="item.id" :value="item.id">
                      {{ item.name }} · {{ moneyText(item.amount) }}
                    </option>
                  </select>
                  <small v-if="paymentSelectedStage" class="form-helper">
                    计划 {{ moneyText(paymentSelectedStage.amount) }} · 已付 {{ moneyText(paymentSelectedStage.settled_amount) }} · 剩余 {{ moneyText(paymentStageRemaining) }}
                  </small>
                </label>
                <label>付款含税金额<input v-model.number="paymentForm.amount" type="number" min="0.01" step="0.01" @input="syncTaxFields(paymentForm)" /></label>
                <label>税率<select v-model.number="paymentForm.tax_rate" @change="syncTaxFields(paymentForm)"><option v-for="item in taxRateOptions" :key="item.value" :value="item.value">{{ item.label }}</option></select></label>
                <label>付款未税金额<input v-model.number="paymentForm.amount_without_tax" type="number" min="0" step="0.01" @input="syncTaxFields(paymentForm, 'net')" /></label>
                <label>税额<input :value="moneyText(paymentForm.tax_amount)" disabled /></label>
                <label>付款日期<input v-model="paymentForm.payment_date" type="date" /></label>
                <label>收款方名称<input v-model.trim="paymentForm.payee_name" placeholder="从供应商带出后可修改" /></label>
                <label>收款银行<input v-model.trim="paymentForm.payee_bank_name" /></label>
                <label>收款账号<input v-model.trim="paymentForm.payee_bank_account" /></label>
                <label class="span-2">备注<textarea v-model.trim="paymentForm.comment" rows="3"></textarea></label>
              </div>
              <section class="contract-attachment-editor cash-attachment-editor">
                <div class="section-head"><div><h3>单据附件</h3><p class="muted">新建时可先选择，保存后自动关联；单个文件最大 50MB</p></div><label class="secondary file-upload-button"><input type="file" multiple accept=".doc,.docx,.xls,.xlsx,.ppt,.pptx,.pdf,.png,.jpg,.jpeg,.webp" :disabled="cashAttachmentUploading === 'PAYMENT'" @change="uploadCashAttachment($event, 'PAYMENT')" />{{ cashAttachmentUploading === 'PAYMENT' ? '上传中…' : '＋ 选择附件' }}</label></div>
                <div v-if="pendingPaymentFiles.length" class="pending-attachment-list">
                  <div v-for="(file, index) in pendingPaymentFiles" :key="`${file.name}-${file.size}-${index}`" class="pending-attachment-row"><div><strong>{{ file.name }}</strong><small>{{ attachmentSizeText(file.size) }} · 待保存后上传</small></div><button class="text-button danger-text" type="button" @click="removePendingFile('PAYMENT', index)">移除</button></div>
                </div>
                <div v-if="editingPaymentId && paymentAttachmentsLoading" class="attachment-save-hint">正在加载已上传附件…</div>
                <div v-else-if="editingPaymentId && !paymentAttachments.length && !pendingPaymentFiles.length" class="attachment-save-hint">暂无附件，可点击右侧按钮选择</div>
                <div v-if="paymentAttachments.length" class="contract-attachment-list compact-attachment-list">
                  <div v-for="attachment in paymentAttachments" :key="attachment.id" class="contract-attachment-row">
                    <div class="attachment-file-icon" :class="`attachment-${attachment.preview_kind}`">{{ attachmentKindLabel(attachment.preview_kind) }}</div>
                    <div class="attachment-file-main"><strong>{{ attachment.file_name }}</strong><small>{{ attachmentSizeText(attachment.file_size) }} · {{ formatDateTime(attachment.created_at) }}</small></div>
                    <div class="table-actions"><button v-if="attachment.can_preview" class="text-button" @click="previewContractAttachment(attachment)">预览</button><button class="text-button" @click="downloadContractAttachment(attachment)">下载</button><button class="text-button danger-text" @click="deleteContractAttachment(attachment)">删除</button></div>
                  </div>
                </div>
              </section>
              <div class="form-footer">
                <button class="secondary" @click="resetPaymentForm">取消</button>
                <button class="primary" @click="savePayment">提交合同付款单</button>
              </div>
            </section>
          </div>
        </section>

        <section v-else-if="page === 'paymentDetail'" class="page-view narrow">
          <div class="page-head">
            <div>
              <div class="eyebrow">合同付款详情 / {{ selectedPayment?.payment_no }}</div>
              <h1>合同付款单详情</h1>
              <p class="muted">提交时间：{{ formatDateTime(selectedPayment?.submitted_at) || "未记录" }}</p>
            </div>
            <div class="actions">
              <span v-if="selectedPayment" class="tag" :class="cashStatusClass(selectedPayment.status)">{{ cashStatusLabel(selectedPayment.status) }}</span>
              <button v-if="selectedPayment?.can_withdraw" class="secondary danger-button" @click="withdrawPayment(selectedPayment)">撤回</button>
              <button class="secondary" @click="canManage('payments') ? go('projectPayments') : go('workbench')">{{ canManage('payments') ? '返回合同付款' : '返回工作台' }}</button>
            </div>
          </div>
          <section v-if="selectedPayment" class="two-columns">
            <section class="card">
              <h2>付款信息</h2>
              <div class="detail-grid">
                <div><small>合同付款单号</small><strong>{{ selectedPayment.payment_no }}</strong></div>
                <div><small>付款日期</small><strong>{{ selectedPayment.payment_date }}</strong></div>
                <div><small>项目</small><button class="detail-link" @click="openProjectDetail({ id: selectedPayment.project_id } as Project)">{{ selectedPayment.project_name }}</button></div>
                <div><small>支出合同</small><button class="detail-link" @click="openContractDetail({ id: selectedPayment.contract_id } as ProjectContract)">{{ selectedPayment.contract_name }}</button><small>{{ selectedPayment.contract_no || "—" }}</small></div>
                <div><small>供应商</small><strong>{{ selectedPayment.counterparty_name || "—" }}</strong></div>
                <div><small>付款阶段</small><strong>{{ selectedPayment.stage_name || "未关联阶段" }}</strong></div>
                <div><small>付款含税金额</small><strong>{{ moneyText(selectedPayment.amount) }}</strong></div>
                <div><small>付款未税金额</small><strong>{{ moneyText(selectedPayment.amount_without_tax) }}</strong></div>
                <div><small>税率 / 税额</small><strong>{{ taxRateText(selectedPayment.tax_rate) }} · {{ moneyText(selectedPayment.tax_amount) }}</strong></div>
                <div><small>阶段计划金额</small><strong>{{ selectedPayment.stage_planned_amount === null || selectedPayment.stage_planned_amount === undefined ? "—" : moneyText(selectedPayment.stage_planned_amount) }}</strong></div>
                <div><small>阶段已付</small><strong>{{ selectedPayment.stage_settled_amount === null || selectedPayment.stage_settled_amount === undefined ? "—" : moneyText(selectedPayment.stage_settled_amount) }}</strong></div>
                <div><small>阶段剩余应付</small><strong>{{ selectedPayment.stage_remaining_amount === null || selectedPayment.stage_remaining_amount === undefined ? "—" : moneyText(selectedPayment.stage_remaining_amount) }}</strong></div>
                <div><small>阶段结算率</small><strong>{{ selectedPayment.stage_settlement_rate === null || selectedPayment.stage_settlement_rate === undefined ? "—" : selectedPayment.stage_settlement_rate + "%" }}</strong></div>
                <div><small>收款方</small><strong>{{ selectedPayment.payee_name }}</strong></div>
                <div><small>收款银行</small><strong>{{ selectedPayment.payee_bank_name || "未填写" }}</strong></div>
                <div><small>收款账号</small><strong>{{ selectedPayment.payee_bank_account || "未填写" }}</strong></div>
                <div class="full"><small>备注</small><strong>{{ selectedPayment.comment || "无" }}</strong></div>
              </div>
              <div v-if="selectedPayment.can_approve" class="cash-approval-confirm">
                <strong>当前节点：{{ selectedPayment.current_node_name || '费用复核' }}</strong>
                <span>复核通过后计入项目成本与已付，并按本阶段含税金额核减应付。</span>
              </div>
              <div v-if="selectedPayment.can_approve" class="actions">
                <button class="primary success-button" @click="approvePayment(selectedPayment)">复核通过</button>
                <button class="secondary danger-button" @click="rejectPayment(selectedPayment)">驳回</button>
              </div>
              <div v-if="selectedPayment.status === 'REJECTED'" class="notice error"><strong>驳回意见</strong><span>{{ selectedPayment.comment || "未填写" }}</span></div>
            </section>
            <section class="card">
              <h2>审批信息</h2>
              <div v-if="selectedPayment.approval_path?.length" class="workflow-track cash-workflow-track">
                <div v-for="node in selectedPayment.approval_path" :key="node.sequence" :class="['workflow-node', node.status.toLowerCase()]">
                  <i>{{ node.sequence }}</i><span><strong>{{ node.node_name }}</strong><small>{{ node.assignees.map(item => item.name).join(' / ') }}{{ node.approval_mode === 'ANY' ? ' · 任一人审批' : '' }}</small></span>
                </div>
              </div>
              <div class="timeline">
                <template v-if="selectedPayment.approval_timeline?.length">
                  <div v-for="entry in selectedPayment.approval_timeline" :key="`${entry.occurred_at}-${entry.event}`"><b>{{ approvalTimelineEventLabel(entry.event) }} · {{ entry.actor_name }}</b><small>{{ formatDateTime(entry.occurred_at) }}<span v-if="entry.status"> · {{ cashStatusLabel(entry.status) }}</span></small><small v-if="entry.comment">{{ entry.comment }}</small></div>
                </template>
                <template v-else>
                  <div><b>{{ selectedPayment.submitted_by_name || "申请人" }} 提交合同付款单</b><small>{{ formatDateTime(selectedPayment.submitted_at) || "未记录" }}</small></div>
                  <div><b>{{ selectedPayment.status === "PENDING" || selectedPayment.status === "PENDING_REVIEW" ? "等待费用复核" : selectedPayment.status === "APPROVED" ? `复核通过 · ${selectedPayment.approved_by_name || "费用复核"}` : selectedPayment.status === "REJECTED" ? `已驳回 · ${selectedPayment.approved_by_name || "费用复核"}` : "已冲销" }}</b><small>{{ formatDateTime(selectedPayment.approved_at) || "待处理" }}</small></div>
                </template>
              </div>
            </section>
           </section>
           <section v-if="selectedPayment" class="card contract-attachments-card cash-detail-attachments">
             <div class="section-head"><div><h2>单据附件</h2><p class="muted">审批时可查看合同、发票或回单等材料</p></div><span class="muted">{{ paymentAttachments.length }} 个文件</span></div>
             <div v-if="paymentAttachmentsLoading" class="empty attachment-empty">正在加载附件…</div>
             <div v-else-if="!paymentAttachments.length" class="empty attachment-empty">暂无单据附件</div>
             <div v-else class="contract-attachment-list">
               <div v-for="attachment in paymentAttachments" :key="attachment.id" class="contract-attachment-row">
                 <div class="attachment-file-icon" :class="`attachment-${attachment.preview_kind}`">{{ attachmentKindLabel(attachment.preview_kind) }}</div>
                 <div class="attachment-file-main"><strong>{{ attachment.file_name }}</strong><small>{{ attachmentSizeText(attachment.file_size) }} · {{ formatDateTime(attachment.created_at) }}</small></div>
                 <div class="table-actions"><button v-if="attachment.can_preview" class="text-button" @click="previewContractAttachment(attachment)">预览</button><button class="text-button" @click="downloadContractAttachment(attachment)">下载</button></div>
               </div>
             </div>
           </section>
           <section v-else class="card empty"><h2>合同付款单不存在</h2><button class="primary" @click="go('projectPayments')">返回合同付款</button></section>
        </section>

        <section v-else-if="page === 'receiptLedger'" class="page-view v3-ops-page">
          <div class="page-head"><div><div class="eyebrow">回款台账</div><h1>回款台账</h1><p class="muted">按项目和收入合同维护月度回款计划；计划不需要审批。</p></div><div class="actions"><button class="secondary" @click="refreshReceiptLedger">刷新</button></div></div>
          <section class="card v3-filter-card"><div class="v3-filters"><label>统计月份<input v-model="receiptLedgerMonth" type="month" /></label><label>项目<select v-model.number="receiptLedgerProject"><option :value="0">全部项目</option><option v-for="item in projects" :key="item.id" :value="item.id">{{ item.name }}</option></select></label><label>客户<select v-model.number="receiptLedgerCustomer"><option :value="0">全部客户</option><option v-for="item in customers" :key="item.id" :value="item.id">{{ item.name }}</option></select></label><label>状态<select v-model="receiptLedgerStatus"><option value="">全部状态</option><option value="UNRECEIVED">未收完</option><option value="COMPLETED">已收完</option><option value="OVERDUE">逾期未收</option></select></label><label class="span-2">关键词<input v-model.trim="receiptLedgerKeyword" type="search" placeholder="项目、合同、客户" @keyup.enter="refreshReceiptLedger" /></label><div class="v3-filter-actions"><button class="primary" @click="refreshReceiptLedger">查询</button><button class="secondary" @click="receiptLedgerProject = 0; receiptLedgerCustomer = 0; receiptLedgerStatus = ''; receiptLedgerKeyword = ''; refreshReceiptLedger()">重置</button></div></div></section>
          <section class="finance-summary-grid"><div><span>合同总额</span><strong>{{ moneyText(receiptLedgerSummary.contract_amount) }}</strong></div><div><span>合同应收</span><strong>{{ moneyText(receiptLedgerSummary.receivable_amount) }}</strong></div><div><span>累计已收</span><strong>{{ moneyText(receiptLedgerSummary.received_amount) }}</strong></div><div><span>实际未收</span><strong>{{ moneyText(receiptLedgerSummary.unreceived_amount) }}</strong></div><div><span>本月计划</span><strong>{{ moneyText(receiptLedgerSummary.current_plan_amount) }}</strong></div><div><span>本月实际</span><strong>{{ moneyText(receiptLedgerSummary.current_actual_amount) }}</strong></div><div><span>完成率</span><strong>{{ receiptLedgerSummary.completion_rate === null ? '—' : `${receiptLedgerSummary.completion_rate}%` }}</strong></div><div><span>逾期未收</span><strong>{{ moneyText(receiptLedgerSummary.overdue_unreceived_amount) }}</strong></div></section>
          <section class="card"><div class="section-head"><div><h2>回款计划与实际</h2><p class="muted">共 {{ receiptLedgerRows.length }} 条收入合同</p></div></div><div v-if="receiptLedgerLoading" class="empty">正在加载回款台账…</div><div v-else-if="!receiptLedgerRows.length" class="empty">当前范围暂无回款数据。</div><div v-else class="table-wrap"><table class="v3-ops-table compact-ledger-table"><thead><tr><th>项目 / 合同</th><th>客户</th><th>应收/已收/未收</th><th>上月计划/实际</th><th>本月计划/实际</th><th>进展与预警</th><th>预计完成</th><th>操作</th></tr></thead><tbody><tr v-for="item in receiptLedgerRows" :key="item.contract_id"><td><strong>{{ item.project_name }}</strong><small>{{ item.contract_name }}</small></td><td>{{ item.customer_name || '—' }}</td><td><strong>{{ moneyText(item.receivable_amount) }}</strong><small>已收 {{ moneyText(item.received_amount) }} · 未收 {{ moneyText(item.unreceived_amount) }}</small></td><td>{{ moneyText(item.previous_plan_amount) }}<small>实际 {{ moneyText(item.previous_actual_amount) }}</small></td><td>{{ moneyText(item.current_plan_amount) }}<small>实际 {{ moneyText(item.current_actual_amount) }} · {{ item.completion_rate === null ? '—' : `${item.completion_rate}%` }}</small></td><td><span v-if="item.warning_tags.length" class="tag warning">{{ item.warning_tags.join('、') }}</span><small>{{ item.progress_note || '未维护进展' }}</small></td><td>{{ item.expected_finish_date || '—' }}</td><td><div class="table-actions"><button class="text-button" @click="openReceiptPlanForm(item)">维护计划</button></div></td></tr></tbody></table></div></section>
          <div v-if="receiptPlanFormOpen" class="modal-backdrop"><section class="modal-card v3-modal"><div class="modal-head"><div><div class="eyebrow">月度回款计划</div><h2>{{ editingReceiptPlan?.contract_name }}</h2></div><button class="modal-close" @click="receiptPlanFormOpen=false">×</button></div><div class="form-grid"><label>计划月份<input v-model="receiptPlanForm.period_month" type="month" /></label><label>本月计划回款<input v-model.number="receiptPlanForm.plan_amount" type="number" min="0" step="0.01" /></label><label>预计完成时间<input v-model="receiptPlanForm.expected_finish_date" type="date" /></label><label class="span-2">项目进展及计划<textarea v-model.trim="receiptPlanForm.progress_note" rows="3"></textarea></label><label class="span-2">备注<textarea v-model.trim="receiptPlanForm.remark" rows="2"></textarea></label></div><div class="form-footer"><button class="secondary" @click="receiptPlanFormOpen=false">取消</button><button class="primary" @click="saveReceiptPlan">保存计划</button></div></section></div>
        </section>

        <section v-else-if="page === 'paymentPlans'" class="page-view v3-ops-page">
          <div class="page-head"><div><div class="eyebrow">付款计划</div><h1>付款计划</h1><p class="muted">用于资金计划收集，不需要审批；实际付款仍通过合同付款或费用流程办理。</p></div><div class="actions"><button class="primary" @click="openPaymentPlanForm()">＋ 新增付款计划</button></div></div>
          <section class="card v3-filter-card"><div class="v3-filters"><label>计划月份<input v-model="paymentPlanMonth" type="month" /></label><label>项目<select v-model.number="paymentPlanProject"><option :value="0">全部项目</option><option v-for="item in projects" :key="item.id" :value="item.id">{{ item.name }}</option></select></label><label>来源<select v-model="paymentPlanSource"><option value="">全部来源</option><option value="CONTRACT_STAGE">支出合同阶段</option><option value="PROJECT_EXPENSE">项目费用</option><option value="MANUAL">手工计划</option></select></label><label>收款方类型<select v-model="paymentPlanPayeeType"><option value="">全部类型</option><option value="SUPPLIER">供应商</option><option value="COMPANY">公司</option><option value="EMPLOYEE">员工</option><option value="EXTERNAL_PERSON">外部个人</option><option value="OTHER">其他</option></select></label><label>状态<select v-model="paymentPlanStatus"><option value="">全部状态</option><option value="DRAFT">草稿</option><option value="SUBMITTED">已列入计划</option><option value="CONVERTED">已转付款</option><option value="CANCELLED">已取消</option></select></label><label class="span-2">关键词<input v-model.trim="paymentPlanKeyword" type="search" placeholder="计划编号、收款方、用途" @keyup.enter="refreshPaymentPlans" /></label><div class="v3-filter-actions"><button class="primary" @click="refreshPaymentPlans">查询</button><button class="secondary" @click="paymentPlanProject=0; paymentPlanSource=''; paymentPlanPayeeType=''; paymentPlanStatus=''; paymentPlanKeyword=''; refreshPaymentPlans()">重置</button></div></div></section>
          <section class="finance-summary-grid"><div><span>计划付款总额</span><strong>{{ moneyText(paymentPlanSummary.planned_amount) }}</strong></div><div><span>加急金额</span><strong>{{ moneyText(paymentPlanSummary.urgent_amount) }}</strong></div><div><span>合同阶段付款</span><strong>{{ moneyText(paymentPlanSummary.contract_stage_amount) }}</strong></div><div><span>项目费用</span><strong>{{ moneyText(paymentPlanSummary.project_expense_amount) }}</strong></div><div><span>个人收款</span><strong>{{ moneyText(paymentPlanSummary.personal_payee_amount) }}</strong></div><div><span>已转付款</span><strong>{{ moneyText(paymentPlanSummary.converted_amount) }}</strong></div></section>
          <section class="card">
            <div class="section-head">
              <div>
                <h2>付款计划列表</h2>
                <p class="muted">共 {{ paymentPlans.length }} 条计划</p>
              </div>
            </div>
            <div v-if="paymentPlansLoading" class="empty">正在加载付款计划…</div>
            <div v-else-if="!paymentPlans.length" class="empty">当前范围暂无付款计划。</div>
            <div v-else class="table-wrap">
              <table class="v3-ops-table compact-ledger-table">
                <thead>
                  <tr>
                    <th>计划编号</th>
                    <th>来源 / 项目</th>
                    <th>类别</th>
                    <th>收款方</th>
                    <th>计划金额</th>
                    <th>计划日期</th>
                    <th>用途</th>
                    <th>状态</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="item in paymentPlans"
                    :key="item.id"
                    class="payment-plan-row"
                    tabindex="0"
                    role="button"
                    title="点击查看付款计划详情"
                    @click="openPaymentPlanDetail(item)"
                    @keydown.enter.prevent="openPaymentPlanDetail(item)"
                  >
                    <td><strong>{{ item.plan_no }}</strong><small>{{ item.period_month }}</small></td>
                    <td>{{ item.source_label }}<small>{{ item.project_name || item.contract_name || '未关联项目合同' }}<template v-if="item.contract_stage_name"> · {{ item.contract_stage_name }}</template></small></td>
                    <td>{{ item.payment_category }}</td>
                    <td>{{ item.payee_type_label }}<small>{{ item.payee_name_snapshot }}<template v-if="item.payee_account_last4"> · 尾号 {{ item.payee_account_last4 }}</template></small></td>
                    <td>{{ moneyText(item.planned_amount) }}</td>
                    <td>{{ item.planned_pay_date || '—' }}</td>
                    <td>{{ item.purpose }}</td>
                    <td><span class="tag" :class="item.status === 'CANCELLED' ? 'danger' : item.status === 'CONVERTED' ? 'success' : 'neutral'">{{ item.status_label }}</span><span v-if="item.is_urgent" class="tag warning">加急</span></td>
                    <td>
                      <div class="table-actions" @click.stop>
                        <button class="text-button" @click="openPaymentPlanDetail(item)">查看</button>
                        <button class="text-button" @click="openPaymentPlanForm(item)">编辑</button>
                        <button v-if="item.status !== 'CANCELLED'" class="text-button danger-text" @click="cancelPaymentPlan(item)">取消</button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
          <div v-if="paymentPlanFormOpen" class="modal-backdrop"><section class="modal-card v3-modal cash-document-modal"><div class="modal-head"><div><div class="eyebrow">付款计划表单</div><h2>{{ editingPaymentPlanId ? '编辑付款计划' : '新增付款计划' }}</h2></div><button class="modal-close" @click="paymentPlanFormOpen=false">×</button></div><div class="form-grid"><label>计划月份<input v-model="paymentPlanForm.period_month" type="month" /></label><label>经办人<select v-model.number="paymentPlanForm.handler_user_id"><option :value="null">请选择</option><option v-for="item in demoUsers" :key="item.id" :value="item.id">{{ item.name }}</option></select></label><label>付款类别<select v-model="paymentPlanForm.payment_category"><option>采购货款</option><option>研发费用</option><option>服务费</option><option>差旅费</option><option>报销款</option><option>劳务费</option><option>税费</option><option>其他</option></select></label><label>来源类型<select v-model="paymentPlanForm.source_type"><option value="CONTRACT_STAGE">支出合同阶段</option><option value="PROJECT_EXPENSE">项目费用</option><option value="MANUAL">手工计划</option></select></label><label v-if="paymentPlanForm.source_type === 'PROJECT_EXPENSE' || paymentPlanForm.source_type === 'MANUAL'">项目<select v-model.number="paymentPlanForm.project_id"><option :value="null">{{ paymentPlanForm.source_type === 'PROJECT_EXPENSE' ? '请选择项目' : '可不选择项目' }}</option><option v-for="item in projects" :key="item.id" :value="item.id">{{ item.name }}</option></select></label><label v-if="paymentPlanForm.source_type === 'CONTRACT_STAGE'">支出合同<select v-model.number="paymentPlanForm.contract_id" @change="applyPaymentPlanContract"><option :value="null" disabled>请选择支出合同</option><option v-for="item in expenseContractOptions" :key="item.id" :value="item.id">{{ item.name }} · {{ item.counterparty_name }}</option></select></label><label v-if="paymentPlanForm.source_type === 'CONTRACT_STAGE'">合同阶段<select v-model.number="paymentPlanForm.contract_stage_id"><option :value="null" disabled>请选择合同阶段</option><option v-for="item in stageOptionsFor(paymentPlanForm.contract_id || 0)" :key="item.id" :value="item.id">{{ item.name }} · {{ moneyText(item.amount) }}</option></select></label><label>收款方类型<select v-model="paymentPlanForm.payee_type"><option value="SUPPLIER">供应商</option><option value="COMPANY">公司</option><option value="EMPLOYEE">员工</option><option value="EXTERNAL_PERSON">外部个人</option><option value="OTHER">其他</option></select></label><label>收款方名称<input v-model.trim="paymentPlanForm.payee_name_snapshot" /></label><label>开户银行<input v-model.trim="paymentPlanForm.payee_bank_snapshot" /></label><label>收款账号<input v-model.trim="paymentPlanForm.payee_account" placeholder="列表仅展示后四位" /></label><label>计划付款金额<input v-model.number="paymentPlanForm.planned_amount" type="number" min="0.01" step="0.01" /></label><label>付款方式<select v-model="paymentPlanForm.payment_method"><option>银行转账</option><option>现金</option><option>票据</option><option>其他</option></select></label><label>计划付款日期<input v-model="paymentPlanForm.planned_pay_date" type="date" /></label><label class="checkbox-field"><input v-model="paymentPlanForm.has_finance_material" type="checkbox" /> 关联合同/财务资料</label><label class="checkbox-field"><input v-model="paymentPlanForm.is_urgent" type="checkbox" /> 加急</label><label class="span-2">资金用途说明<textarea v-model.trim="paymentPlanForm.purpose" rows="3"></textarea></label><label class="span-2">备注<textarea v-model.trim="paymentPlanForm.remark" rows="2"></textarea></label></div><div class="form-footer"><button class="secondary" @click="paymentPlanFormOpen=false">取消</button><button class="primary" @click="savePaymentPlan">保存计划</button></div></section></div>
          <div v-if="selectedPaymentPlan" class="modal-backdrop" @click.self="selectedPaymentPlan = null">
            <section class="modal-card v3-modal payment-plan-detail-modal" role="dialog" aria-modal="true">
              <div class="modal-head">
                <div>
                  <div class="eyebrow">付款计划详情</div>
                  <h2>{{ selectedPaymentPlan.plan_no }}</h2>
                  <p class="muted">{{ selectedPaymentPlan.period_month }} · {{ selectedPaymentPlan.source_label }}</p>
                </div>
                <button class="modal-close" aria-label="关闭弹窗" @click="selectedPaymentPlan = null">×</button>
              </div>
              <div class="detail-grid">
                <div><small>计划状态</small><strong>{{ selectedPaymentPlan.status_label }}</strong></div>
                <div><small>付款类别</small><strong>{{ selectedPaymentPlan.payment_category }}</strong></div>
                <div><small>项目</small><strong>{{ selectedPaymentPlan.project_name || '未关联项目' }}</strong></div>
                <div><small>支出合同</small><strong>{{ selectedPaymentPlan.contract_name || '未关联合同' }}</strong></div>
                <div><small>合同阶段</small><strong>{{ selectedPaymentPlan.contract_stage_name || '未关联阶段' }}</strong></div>
                <div><small>经办人</small><strong>{{ selectedPaymentPlan.handler_name || '未填写' }}</strong></div>
                <div><small>收款方类型</small><strong>{{ selectedPaymentPlan.payee_type_label }}</strong></div>
                <div><small>收款方名称</small><strong>{{ selectedPaymentPlan.payee_name_snapshot }}</strong></div>
                <div><small>开户银行</small><strong>{{ selectedPaymentPlan.payee_bank_snapshot || '未填写' }}</strong></div>
                <div><small>收款账号</small><strong>{{ selectedPaymentPlan.payee_account_last4 ? `尾号 ${selectedPaymentPlan.payee_account_last4}` : '未填写' }}</strong></div>
                <div><small>计划付款金额</small><strong>{{ moneyText(selectedPaymentPlan.planned_amount) }}</strong></div>
                <div><small>计划付款日期</small><strong>{{ selectedPaymentPlan.planned_pay_date || '未填写' }}</strong></div>
                <div><small>付款方式</small><strong>{{ selectedPaymentPlan.payment_method }}</strong></div>
                <div><small>资料与加急</small><strong>{{ selectedPaymentPlan.has_finance_material ? '有关联合同/财务资料' : '未关联合同/财务资料' }} · {{ selectedPaymentPlan.is_urgent ? '加急' : '普通' }}</strong></div>
                <div class="full"><small>资金用途说明</small><strong>{{ selectedPaymentPlan.purpose || '未填写' }}</strong></div>
                <div class="full"><small>备注</small><strong>{{ selectedPaymentPlan.remark || '无' }}</strong></div>
              </div>
              <div class="form-footer">
                <button class="secondary" @click="selectedPaymentPlan = null">关闭</button>
                <button class="primary" @click="selectedPaymentPlan && openPaymentPlanForm(selectedPaymentPlan)">编辑计划</button>
              </div>
            </section>
          </div>
        </section>

        <section v-else-if="page === 'expenseContractAnalysis'" class="page-view v3-ops-page expense-analysis-page">
          <div class="page-head"><div><div class="eyebrow">项目合同 · 支出</div><h1>支出合同经营分析</h1><p class="muted">{{ expenseAnalysisSupplier ? expenseAnalysisSupplierOptions.find((item) => item.id === expenseAnalysisSupplier)?.name || '供应商' : '全部可见项目' }}</p></div><div class="actions"><button class="secondary" :disabled="!visibleExpenseAnalysisStages.length" @click="exportExpenseAnalysis">导出明细</button><button class="secondary" @click="refreshExpenseContractAnalysis">刷新</button></div></div>
          <section class="expense-analysis-filters"><label>供应商<select v-model.number="expenseAnalysisSupplier" @change="expenseAnalysisContract = 0; refreshExpenseContractAnalysis()"><option :value="0">全部供应商</option><option v-for="item in expenseAnalysisSupplierOptions" :key="item.id" :value="item.id">{{ item.name }}</option></select></label><label>项目<select v-model.number="expenseAnalysisProject" @change="expenseAnalysisContract = 0; refreshExpenseContractAnalysis()"><option :value="0">全部项目</option><option v-for="item in expenseAnalysisProjectOptions" :key="item.id" :value="item.id">{{ item.name }}</option></select></label><label>合同状态<select v-model="expenseAnalysisStatus" @change="expenseAnalysisContract = 0; refreshExpenseContractAnalysis()"><option value="">全部有效</option><option value="ACTIVE">执行中</option><option value="COMPLETED">已完成</option><option value="DRAFT">草稿</option><option value="TERMINATED">已终止</option></select></label><label>合同名称或编号<input v-model.trim="expenseAnalysisKeyword" type="search" placeholder="搜索合同" @keyup.enter="refreshExpenseContractAnalysis" /></label><button class="primary" @click="refreshExpenseContractAnalysis">查询</button><button class="secondary" @click="resetExpenseContractAnalysis">重置</button></section>
          <div v-if="expenseAnalysisLoading" class="empty">正在汇总支出合同…</div>
          <div v-else-if="expenseAnalysisError" class="empty error-state"><strong>加载失败</strong><span>{{ expenseAnalysisError }}</span><button class="secondary" @click="refreshExpenseContractAnalysis">重试</button></div>
          <template v-else-if="expenseAnalysis">
            <section class="expense-analysis-metrics"><div><span>支出合同</span><strong>{{ expenseAnalysis.summary.contract_count }} <small>份</small></strong><small>{{ expenseAnalysis.summary.supplier_count }} 家供应商</small></div><div><span>合同总额</span><strong>{{ moneyText(expenseAnalysis.summary.contract_amount) }}</strong><small v-if="expenseAnalysis.summary.supplier_share !== null">占当前公司范围 {{ expenseAnalysis.summary.supplier_share }}%</small></div><div><span>阶段应付</span><strong>{{ moneyText(expenseAnalysis.summary.stage_amount) }}</strong></div><div><span>已付金额</span><strong>{{ moneyText(expenseAnalysis.summary.paid_amount) }}</strong><small>支付率 {{ expenseAnalysis.summary.payment_rate ?? 0 }}%</small></div><div><span>审批中金额</span><strong>{{ moneyText(expenseAnalysis.summary.pending_amount) }}</strong></div><div><span>待付余额</span><strong>{{ moneyText(expenseAnalysis.summary.remaining_amount) }}</strong><small>含审批中金额</small></div></section>
            <div v-if="expenseAnalysis.summary.missing_planned_date_count" class="expense-analysis-notice">{{ expenseAnalysis.summary.stage_count }} 个付款阶段中，{{ expenseAnalysis.summary.missing_planned_date_count }} 个未填写计划付款日。逾期和未来 30 天应付金额暂不计算。</div>
            <section v-else class="expense-analysis-due"><span>逾期待付 <strong>{{ moneyText(expenseAnalysis.summary.overdue_amount) }}</strong></span><span>未来 30 天应付 <strong>{{ moneyText(expenseAnalysis.summary.upcoming_amount) }}</strong></span></section>
            <section class="expense-analysis-track"><div class="section-head"><h2>阶段资金分布</h2><span>以阶段应付金额为基数</span></div><div class="expense-analysis-rail"><span class="paid" :style="{ width: `${Math.min(100, expenseAnalysis.summary.paid_amount / (expenseAnalysis.summary.stage_amount || 1) * 100)}%` }"></span><span class="pending" :style="{ width: `${Math.min(100, expenseAnalysis.summary.pending_amount / (expenseAnalysis.summary.stage_amount || 1) * 100)}%` }"></span></div><div class="expense-analysis-legend"><span>已付 {{ moneyText(expenseAnalysis.summary.paid_amount) }}</span><span>审批中 {{ moneyText(expenseAnalysis.summary.pending_amount) }}</span><span>尚未覆盖 {{ moneyText(Math.max(expenseAnalysis.summary.stage_amount - expenseAnalysis.summary.paid_amount - expenseAnalysis.summary.pending_amount, 0)) }}</span></div></section>
            <section class="expense-analysis-insights"><div><div class="section-head"><h2>经营关注</h2></div><div class="expense-analysis-risks"><button :class="{ active: expenseAnalysisIssue === 'missing' }" @click="expenseAnalysisIssue = expenseAnalysisIssue === 'missing' ? '' : 'missing'"><span>缺少计划付款日</span><strong>{{ expenseAnalysis.summary.missing_planned_date_count }} 个阶段</strong></button><button :class="{ active: expenseAnalysisIssue === 'pending' }" @click="expenseAnalysisIssue = expenseAnalysisIssue === 'pending' ? '' : 'pending'"><span>审批中付款</span><strong>{{ expenseAnalysis.summary.pending_payment_count }} 笔</strong></button><button :class="{ active: expenseAnalysisIssue === 'overpaid' }" @click="expenseAnalysisIssue = expenseAnalysisIssue === 'overpaid' ? '' : 'overpaid'"><span>阶段超额付款</span><strong>{{ expenseAnalysis.summary.overpaid_stage_count }} 个</strong></button><div><span>阶段金额与合同不一致</span><strong>{{ expenseAnalysis.summary.mismatched_contract_count }} 份合同</strong></div></div></div><div><div class="section-head"><h2>近 6 月申请与支付</h2></div><div class="expense-analysis-trend"><div v-for="item in expenseAnalysis.trend" :key="item.month"><small>{{ item.month.slice(5) }}月</small><span class="expense-analysis-trend-bars"><i class="applied" :style="{ height: `${Math.max(3, item.applied_amount / Math.max(...expenseAnalysis.trend.map((row) => Math.max(row.applied_amount, row.paid_amount, 1))) * 100)}%` }"></i><i class="paid" :style="{ height: `${Math.max(3, item.paid_amount / Math.max(...expenseAnalysis.trend.map((row) => Math.max(row.applied_amount, row.paid_amount, 1))) * 100)}%` }"></i></span><span>{{ moneyText(item.applied_amount) }}<small>申请</small></span><span>{{ moneyText(item.paid_amount) }}<small>已付</small></span></div></div></div></section>
            <section class="expense-analysis-efficiency"><span>已完成付款审批 <strong>{{ expenseAnalysis.approval_efficiency.completed_count }} 笔</strong></span><span>审批中 <strong>{{ expenseAnalysis.summary.pending_payment_count }} 笔</strong></span><span>审批时长中位数 <strong>{{ expenseAnalysis.approval_efficiency.median_hours === null ? '—' : `${expenseAnalysis.approval_efficiency.median_hours} 小时` }}</strong></span><span>P90 <strong>{{ expenseAnalysis.approval_efficiency.p90_hours === null ? '—' : `${expenseAnalysis.approval_efficiency.p90_hours} 小时` }}</strong></span></section>
            <section v-if="!expenseAnalysisSupplier && expenseAnalysis.suppliers.length" class="expense-analysis-suppliers"><div class="section-head"><h2>供应商分布</h2><span>按合同额排序</span></div><div class="expense-analysis-supplier-list"><button v-for="item in expenseAnalysis.suppliers" :key="item.id" @click="expenseAnalysisSupplier = item.id; expenseAnalysisContract = 0; refreshExpenseContractAnalysis()"><strong>{{ item.name }}</strong><span>{{ item.contract_count }} 份 · {{ moneyText(item.contract_amount) }}</span><small>已付 {{ moneyText(item.paid_amount) }}</small></button></div></section>
            <section class="expense-analysis-detail expense-analysis-contracts">
              <div class="section-head"><h2>合同汇总</h2><span>{{ expenseAnalysisContractRows.length }} 份</span></div>
              <div v-if="expenseAnalysisContractRows.length" class="table-wrap">
                <table class="v3-ops-table">
                  <thead><tr><th>合同</th><th>供应商 / 项目</th><th>合同额</th><th>已付</th><th>审批中</th><th>未付</th><th>当前阶段待付</th><th>阶段配置</th></tr></thead>
                  <tbody>
                    <tr v-for="item in expenseAnalysisContractRows" :key="item.id">
                      <td><button class="text-button" @click="openExpenseAnalysisContract(item.id)">{{ item.name }}</button><small>{{ item.contract_no }}</small></td>
                      <td>{{ item.supplier_name }}<small>{{ item.project_name }}</small></td>
                      <td>{{ moneyText(item.amount) }}</td>
                      <td>{{ moneyText(item.paid_amount) }}</td>
                      <td>{{ moneyText(item.pending_amount) }}</td>
                      <td>{{ moneyText(item.remaining_amount) }}</td>
                      <td><strong v-if="item.currentStage">{{ moneyText(item.currentStage.remaining_amount) }}</strong><span v-else>—</span><small>{{ item.currentStage?.name || (item.stages.length ? '阶段已付清' : '未配置阶段') }}</small></td>
                      <td><span :class="{ 'warning-number': Math.abs(item.stage_amount - item.amount) > 0.01 }">{{ moneyText(item.stage_amount) }}</span></td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </section>
            <section class="expense-analysis-detail">
              <div class="section-head"><div><h2>合同与阶段明细</h2><span>显示 {{ visibleExpenseAnalysisContractGroups.length }} 份合同、{{ visibleExpenseAnalysisStages.length }} / {{ expenseAnalysis.stages.length }} 个阶段</span></div><div class="expense-analysis-detail-filters"><label>合同<select v-model.number="expenseAnalysisContract"><option :value="0">全部合同</option><option v-for="item in expenseAnalysis.contracts" :key="item.id" :value="item.id">{{ item.name }}</option></select></label><label>数据问题<select v-model="expenseAnalysisIssue"><option value="">全部阶段</option><option value="missing">缺少计划日期</option><option value="pending">审批中付款</option><option value="overpaid">阶段超额付款</option></select></label></div></div>
              <div v-if="!expenseAnalysis.contracts.length" class="empty">当前范围暂无支出合同</div>
              <div v-else-if="!visibleExpenseAnalysisContractGroups.length" class="empty">当前条件下暂无合同或阶段</div>
              <div v-else class="table-wrap">
                <table class="v3-ops-table expense-analysis-stage-table">
                  <thead><tr><th>合同阶段</th><th>阶段金额</th><th>计划付款日</th><th>付款申请时间</th><th>最后审批完成时间</th><th>状态</th><th>已付</th><th>审批中</th><th>待付</th></tr></thead>
                  <tbody v-for="contract in visibleExpenseAnalysisContractGroups" :key="contract.id">
                    <tr class="expense-analysis-contract-group">
                      <th colspan="9" scope="rowgroup">
                        <div class="expense-analysis-contract-heading">
                          <div><button class="text-button" @click="openExpenseAnalysisContract(contract.id)">{{ contract.name }}</button><small>{{ contract.contract_no }} · {{ contract.supplier_name }} · {{ contract.project_name }}</small></div>
                          <div class="expense-analysis-contract-totals"><span>合同额 {{ moneyText(contract.amount) }}</span><span>待付 {{ moneyText(contract.remaining_amount) }}</span><span>{{ contract.visibleStages.length }} 个阶段</span></div>
                        </div>
                      </th>
                    </tr>
                    <tr v-for="stage in contract.visibleStages" :key="stage.id">
                      <td><strong>{{ stage.name }}</strong><small>{{ stage.payment_count }} 笔付款</small></td>
                      <td>{{ moneyText(stage.amount) }}</td>
                      <td>{{ stage.planned_date || '未填写' }}</td>
                      <td>{{ stage.payment_applied_at ? formatDateTime(stage.payment_applied_at) : '未填写' }}</td>
                      <td>{{ stage.latest_approval_completed_at ? formatDateTime(stage.latest_approval_completed_at) : '—' }}</td>
                      <td><span class="tag" :class="stage.pending_amount > 0 ? 'warning' : stage.remaining_amount === 0 ? 'success' : 'neutral'">{{ stage.pending_amount > 0 ? '审批中' : stage.remaining_amount === 0 ? '已付清' : stage.paid_amount > 0 ? '部分已付' : '未申请' }}</span></td>
                      <td>{{ moneyText(stage.paid_amount) }}</td>
                      <td>{{ moneyText(stage.pending_amount) }}</td>
                      <td>{{ moneyText(stage.remaining_amount) }}</td>
                    </tr>
                    <tr v-if="!contract.visibleStages.length"><td colspan="9" class="expense-analysis-no-stages">尚未配置付款阶段</td></tr>
                  </tbody>
                </table>
              </div>
            </section>
          </template>
        </section>

        <section v-else-if="page === 'businessAnalysis'" class="page-view v3-ops-page">
          <div class="page-head"><div><div class="eyebrow">经营分析</div><h1>经营分析</h1><p class="muted">独立查看回款计划、付款计划、净现金流和风险项目。</p></div><div class="actions"><input v-model="businessAnalysisMonth" type="month" /><button class="primary" @click="refreshBusinessAnalysis">查询</button></div></div>
          <div v-if="businessAnalysisLoading" class="empty">正在加载经营分析…</div><template v-else-if="businessAnalysis"><section class="finance-summary-grid"><div><span>本月计划回款</span><strong>{{ moneyText(businessAnalysis.receipt_summary.current_plan_amount) }}</strong></div><div><span>本月实际回款</span><strong>{{ moneyText(businessAnalysis.receipt_summary.current_actual_amount) }}</strong></div><div><span>回款完成率</span><strong>{{ businessAnalysis.receipt_summary.completion_rate === null ? '—' : `${businessAnalysis.receipt_summary.completion_rate}%` }}</strong></div><div><span>本月计划付款</span><strong>{{ moneyText(businessAnalysis.payment_summary.planned_amount) }}</strong></div><div><span>资金净流入</span><strong>{{ moneyText(businessAnalysis.net_cash_flow) }}</strong></div><div><span>逾期未收</span><strong>{{ moneyText(businessAnalysis.receipt_summary.overdue_unreceived_amount) }}</strong></div></section><section class="business-analysis-grid"><div class="card"><div class="section-head"><h2>近 6 月收付趋势</h2></div><div class="mini-trend"><div v-for="item in businessAnalysis.trend" :key="item.period_month" class="mini-trend-row"><span>{{ item.period_month }}</span><i :style="{ width: `${Math.min(100, Math.max(4, item.actual_receipt_amount / Math.max(...businessAnalysis.trend.map((t) => Math.max(t.actual_receipt_amount, t.payment_plan_amount, 1))) * 100))}%` }"></i><b>{{ moneyText(item.actual_receipt_amount) }}</b><em>{{ moneyText(item.payment_plan_amount) }}</em></div></div></div><div class="card"><div class="section-head"><h2>风险项目排行</h2><button class="text-button" @click="go('receiptLedger')">去回款台账</button></div><div v-if="!businessAnalysis.risk_projects.length" class="empty">暂无风险项目</div><div v-else class="risk-list"><button v-for="item in businessAnalysis.risk_projects" :key="item.contract_id" @click="receiptLedgerProject = item.project_id; receiptLedgerMonth = businessAnalysisMonth; go('receiptLedger')"><strong>{{ item.project_name }}</strong><small>{{ item.contract_name }} · 未收 {{ moneyText(item.unreceived_amount) }}</small><span>{{ item.warning_tags.join('、') || '关注' }}</span></button></div></div><div class="card"><div class="section-head"><h2>加急付款计划</h2><button class="text-button" @click="go('paymentPlans')">去付款计划</button></div><div v-if="!businessAnalysis.urgent_payments.length" class="empty">暂无加急付款计划</div><div v-else class="risk-list"><button v-for="item in businessAnalysis.urgent_payments" :key="item.id" @click="paymentPlanMonth = businessAnalysisMonth; paymentPlanKeyword = item.plan_no; go('paymentPlans')"><strong>{{ item.payee_name_snapshot }}</strong><small>{{ item.purpose }} · {{ moneyText(item.planned_amount) }}</small><span>{{ item.planned_pay_date || '待定' }}</span></button></div></div></section></template><div v-else class="empty">请选择月份后查询经营分析。</div>
        </section>

        <section v-else-if="page === 'projectExpenses' || page === 'laborCosts'" class="page-view expense-page">
          <div class="page-head">
            <div><div class="eyebrow">项目成本复核</div><h1>{{ page === 'laborCosts' ? '人工成本结转' : '项目费用' }}</h1><p class="muted">{{ page === 'laborCosts' ? '按会计期间把人工成本结转到项目，复核通过后计入项目成本。' : '项目发生的各类费用，按统一 8 项预算项归集，复核通过后计入项目成本。' }}</p></div>
              <button v-if="page === 'laborCosts' && canAction('labor_costs', 'CREATE')" class="secondary" @click="openImport('labor_costs')">导入结转单</button>
              <button v-if="canAction(costEntryResourceKey, 'CREATE')" class="primary" @click="openExpenseForm">＋ 新增{{ page === 'laborCosts' ? '结转单' : '费用单' }}</button>
            </div>
          <section class="card filter-card expense-filter-card">
            <div class="filter-grid">
              <label>项目<select v-model.number="expenseFilterProject"><option :value="0">全部项目</option><option v-for="item in projects" :key="item.id" :value="item.id">{{ item.name }}</option></select></label>
              <label v-if="page === 'laborCosts'">会计期间<input v-model="expenseFilterMonth" type="month" /></label>
              <label>状态<select v-model="expenseFilterStatus"><option value="">全部状态</option><option value="DRAFT">草稿</option><option value="PENDING_REVIEW">待复核</option><option value="APPROVED">已通过</option><option value="REJECTED">已驳回</option><option value="REVERSED">已冲销</option></select></label>
              <label>开始日期<input v-model="expenseFilterStart" type="date" /></label><label>结束日期<input v-model="expenseFilterEnd" type="date" /></label>
              <label>单号/说明<input v-model.trim="expenseFilterKeyword" placeholder="输入单号或说明" @keyup.enter="refreshProjectExpenses" /></label>
            </div>
            <div class="filter-actions"><button class="primary" @click="expensePage = 1; refreshProjectExpenses()">查询</button><button class="secondary" @click="expenseFilterProject=0; expenseFilterMonth=''; expenseFilterStatus=''; expenseFilterStart=''; expenseFilterEnd=''; expenseFilterKeyword=''; expensePage=1; refreshProjectExpenses()">重置</button></div>
          </section>
          <section class="card table-card">
            <div class="section-head"><div><h2>{{ page === 'laborCosts' ? '结转台账' : '费用台账' }}</h2><p class="muted">共 {{ projectExpenseTotal }} 条 · 已通过 {{ moneyText(costEntrySummary.total_amount || 0) }} · 待复核 {{ moneyText(costEntrySummary.pending_amount || 0) }}</p></div></div>
            <div class="table-wrap"><table><thead><tr><th>单据编号</th><th>项目</th><th>预算项</th><th>申请人</th><th>{{ page === 'laborCosts' ? '会计期间' : '发生日期' }}</th><template v-if="page === 'laborCosts'"><th>填报日期</th><th>金额</th></template><template v-else><th>含税金额</th><th>未税金额</th></template><th>状态</th><th>操作</th></tr></thead><tbody><tr v-for="item in projectExpenses" :key="item.id"><td><button class="detail-link" @click="openExpenseDetail(item)">{{ item.cost_no }}</button></td><td><strong>{{ item.project_name }}</strong><small>{{ item.project_code }}</small></td><td>{{ item.budget_item_name || '未归集' }}</td><td>{{ item.applicant_name }}</td><td>{{ page === 'laborCosts' ? (item.accounting_month || '—') : (item.occurred_on || '—') }}</td><template v-if="page === 'laborCosts'"><td>{{ item.fill_date || '—' }}</td><td>{{ moneyText(item.amount) }}</td></template><template v-else><td>{{ moneyText(item.amount) }}</td><td>{{ moneyText(item.amount_without_tax) }}</td></template><td><span class="tag" :class="costEntryStatusClass(item.status)">{{ costEntryStatusLabel(item.status) }}</span></td><td><div class="table-actions"><button class="text-button" @click="openExpenseDetail(item)">查看</button><button v-if="item.can_withdraw" class="text-button danger-text" @click="withdrawCostEntry(item)">撤回</button><button v-if="item.can_edit" class="text-button" @click="editCostEntry(item)">编辑</button></div></td></tr></tbody></table></div>
            <div v-if="!projectExpenses.length" class="empty">暂无符合条件的单据</div>
            <div class="pagination"><button class="secondary" :disabled="expensePage<=1" @click="expensePage--; refreshProjectExpenses()">上一页</button><span>第 {{ expensePage }} 页</span><button class="secondary" :disabled="expensePage * expensePageSize >= projectExpenseTotal" @click="expensePage++; refreshProjectExpenses()">下一页</button><select v-model.number="expensePageSize" @change="expensePage=1; refreshProjectExpenses()"><option :value="10">10 条/页</option><option :value="20">20 条/页</option><option :value="50">50 条/页</option></select></div>
          </section>
          <div v-if="expenseFormOpen" class="modal-backdrop">
            <section class="modal-card expense-form-modal">
              <div class="modal-head"><div><span class="eyebrow">成本单草稿</span><h2>{{ selectedExpense ? '编辑成本单' : (page === 'laborCosts' ? '新增人工成本结转' : '新增项目费用') }}</h2></div><button class="modal-close" aria-label="关闭" @click="expenseFormOpen=false">×</button></div>
              <div class="expense-form-section"><h3>基本信息</h3><div class="form-grid three-cols"><label>项目<select v-model.number="costEntryForm.project_id" @change="loadProjectBudgetItems(costEntryForm.project_id)"><option :value="0" disabled>请选择项目</option><option v-for="item in projects" :key="item.id" :value="item.id">{{ item.name }}</option></select></label><label v-if="costEntryForm.entry_kind === 'PERSONNEL_COST'">会计期间<input v-model="costEntryForm.accounting_month" type="month" /></label><label v-else>发生日期<input v-model="costEntryForm.occurred_on" type="date" /></label><template v-if="costEntryForm.entry_kind === 'PERSONNEL_COST'"><label>填报日期<input :value="costEntryForm.fill_date" disabled /><small>填报日期由系统取当天自动生成，不可修改</small></label><label>金额<input v-model.number="costEntryForm.amount" type="number" min="0.01" step="0.01" /></label></template><template v-else><label>含税金额<input v-model.number="costEntryForm.amount" type="number" min="0.01" step="0.01" @input="syncTaxFields(costEntryForm)" /></label><label>税率<select v-model.number="costEntryForm.tax_rate" @change="syncTaxFields(costEntryForm)"><option v-for="item in taxRateOptions" :key="item.value" :value="item.value">{{ item.label }}</option></select></label><label>未税金额<input v-model.number="costEntryForm.amount_without_tax" type="number" min="0" step="0.01" @input="syncTaxFields(costEntryForm, 'net')" /><small>多张发票税率不一致时，可手动填写实际入账未税金额，保存以此为准。</small></label><label>税额<input :value="moneyText(costEntryForm.tax_amount)" disabled /></label></template></div></div>
              <div class="expense-form-section"><h3>预算归集</h3><div class="form-grid three-cols"><label v-if="costEntryForm.entry_kind === 'PERSONNEL_COST'">预算项<input value="人工费用" disabled /><small>人工成本结转固定归集到「人工费用」，无需选择</small></label><label v-else>预算项<select v-model.number="costEntryForm.budget_item_id"><option :value="0">{{ projectBudgetLoading ? '正在加载预算项…' : '不归集' }}</option><option v-for="item in budgetOptionsForExpense" :key="item.id" :value="item.id">{{ item.name }}</option></select></label></div></div>
              <div class="expense-form-section"><h3>附件与说明</h3><div class="form-grid"><label class="span-2">说明<textarea v-model.trim="costEntryForm.description" rows="3"></textarea></label><label class="file-drop span-2">选择凭证（可选）<input type="file" multiple accept=".doc,.docx,.xls,.xlsx,.ppt,.pptx,.pdf,.png,.jpg,.jpeg,.webp" @change="chooseExpenseFiles" /><span>{{ pendingExpenseFiles.length ? `已选择 ${pendingExpenseFiles.length} 个文件` : '可不上传附件，选择后保存会自动上传' }}</span></label></div></div>
              <div class="form-footer"><button class="secondary" @click="expenseFormOpen=false">取消</button><button class="secondary" :disabled="expenseFormSaving" @click="saveCostEntry(false)">保存草稿</button><button class="primary" :disabled="expenseFormSaving" @click="saveCostEntry(true)">{{ expenseFormSaving ? '正在保存…' : '提交复核' }}</button></div>
            </section>
          </div>
        </section>

        <section v-else-if="page === 'expenseDetail'" class="page-view expense-detail-page">
          <div class="page-head"><div><div class="eyebrow">成本单详情 / {{ selectedExpense?.cost_no }}</div><h1>成本单详情</h1><p class="muted">{{ costKindLabel(selectedExpense?.entry_kind || 'PROJECT_EXPENSE') }} · 一级费用复核通过后计入项目成本</p></div><div class="actions"><span v-if="selectedExpense" class="tag" :class="costEntryStatusClass(selectedExpense.status)">{{ costEntryStatusLabel(selectedExpense.status) }}</span><button v-if="selectedExpense?.can_withdraw" class="secondary danger-button" @click="withdrawCostEntry(selectedExpense)">撤回</button><button class="secondary" @click="go(selectedExpense?.entry_kind === 'PERSONNEL_COST' ? 'laborCosts' : 'projectExpenses')">返回台账</button></div></div>
          <template v-if="selectedExpense">
            <section class="expense-hero-grid"><div class="expense-kpi"><span>{{ selectedExpense.entry_kind === 'PERSONNEL_COST' ? '结转金额' : '含税金额' }}</span><strong>{{ moneyText(selectedExpense.amount) }}</strong><small v-if="selectedExpense.entry_kind === 'PERSONNEL_COST'">填报日期 {{ selectedExpense.fill_date || '—' }}</small></div><div v-if="selectedExpense.entry_kind !== 'PERSONNEL_COST'" class="expense-kpi"><span>未税金额 / 税额</span><strong>{{ moneyText(selectedExpense.amount_without_tax) }}</strong><small>{{ taxRateText(selectedExpense.tax_rate) }} · 税额 {{ moneyText(selectedExpense.tax_amount) }}</small></div><div class="expense-kpi"><span>归集预算项</span><strong>{{ selectedExpense.budget_item_name || '未归集' }}</strong></div><div class="expense-kpi"><span>{{ selectedExpense.entry_kind === 'PERSONNEL_COST' ? '会计期间' : '发生日期' }}</span><strong>{{ selectedExpense.entry_kind === 'PERSONNEL_COST' ? (selectedExpense.accounting_month || '—') : (selectedExpense.occurred_on || '—') }}</strong></div><div class="expense-kpi"><span>同期间单据数</span><strong>{{ selectedExpense.same_month_count }}</strong></div></section>
            <section class="expense-detail-grid"><section class="card"><div class="section-head"><div><h2>单据信息</h2><p class="muted">{{ selectedExpense.project_name }} · {{ selectedExpense.project_code }}</p></div><button v-if="selectedExpense.can_edit" class="secondary" @click="editCostEntry(selectedExpense)">编辑草稿</button></div><div class="detail-grid"><div><small>单据编号</small><strong>{{ selectedExpense.cost_no }}</strong></div><div><small>单据类型</small><strong>{{ costKindLabel(selectedExpense.entry_kind) }}</strong></div><div><small>申请人</small><strong>{{ selectedExpense.applicant_name }}</strong></div><div v-if="selectedExpense.entry_kind === 'PERSONNEL_COST'"><small>填报日期</small><strong>{{ selectedExpense.fill_date || '—' }}</strong></div><div><small>所属部门</small><strong>{{ selectedExpense.applicant_department_name || '未分配' }}</strong></div><div class="full"><small>说明</small><strong>{{ selectedExpense.description || '无' }}</strong></div></div></section>
              <section class="card"><h2>复核信息</h2><div class="workflow-track"><div :class="['workflow-node', selectedExpense.status === 'APPROVED' ? 'approved' : selectedExpense.status === 'REJECTED' ? 'rejected' : selectedExpense.status === 'PENDING_REVIEW' ? 'pending' : 'draft']"><i>1</i><span><strong>费用复核</strong><small>{{ selectedExpense.reviewed_by_name || '待费用复核岗位处理' }}</small></span></div></div><div class="timeline"><div v-if="selectedExpense.submitted_at"><b>{{ selectedExpense.submitted_by_name || '申请人' }} 提交复核</b><small>{{ formatDateTime(selectedExpense.submitted_at) }}</small></div><div v-if="selectedExpense.reviewed_at"><b>{{ selectedExpense.reviewed_by_name }} {{ costEntryStatusLabel(selectedExpense.status) }}</b><small>{{ formatDateTime(selectedExpense.reviewed_at) }}<span v-if="selectedExpense.review_comment"> · {{ selectedExpense.review_comment }}</span></small></div><div v-else><b>等待费用复核</b><small>{{ formatDateTime(selectedExpense.created_at) }}</small></div></div></section>
            </section>
            <section class="card contract-attachments-card"><div class="section-head"><div><h2>单据附件</h2><p class="muted">复核依据与费用凭证</p></div><span>{{ selectedExpense.attachments.length }} 个文件</span></div><div v-if="!selectedExpense.attachments.length" class="empty">暂无附件</div><div v-else class="contract-attachment-list"><div v-for="attachment in selectedExpense.attachments" :key="attachment.id" class="contract-attachment-row"><div class="attachment-file-icon" :class="`attachment-${attachment.preview_kind}`">{{ attachmentKindLabel(attachment.preview_kind) }}</div><div class="attachment-file-main"><strong>{{ attachment.file_name }}</strong><small>{{ attachmentSizeText(attachment.file_size) }} · {{ formatDateTime(attachment.created_at) }}</small></div><div class="table-actions"><button v-if="attachment.can_preview" class="text-button" @click="previewContractAttachment(attachment)">预览</button><button class="text-button" @click="downloadContractAttachment(attachment)">下载</button></div></div></div></section>
            <section v-if="selectedExpense.can_review" class="card expense-action-bar"><div><strong>当前节点：费用复核</strong><small>请核对项目、预算项、金额；如有附件请一并查看</small></div><textarea v-model.trim="costEntryActionComment" rows="2" placeholder="复核意见"></textarea><div class="actions"><button class="secondary danger-button" @click="costEntryRejectOpen = true">驳回</button><button class="primary" :disabled="costEntryApproving" @click="approveCostEntry">{{ costEntryApproving ? "处理中…" : "复核通过" }}</button></div></section>
            <section v-else-if="selectedExpense.status === 'DRAFT' || selectedExpense.status === 'REJECTED'" class="card expense-action-bar"><div><strong>草稿可继续编辑</strong><small>提交后进入费用复核</small></div><div class="actions"><button class="primary" @click="submitCostEntry">提交复核</button></div></section>
            <section v-else-if="selectedExpense.can_reverse" class="card expense-action-bar"><div><strong>已通过单据可冲销</strong><small>冲销后按净额口径扣减项目成本</small></div><div class="actions"><button class="secondary danger-button" @click="costEntryReverseOpen = true">冲销</button></div></section>
          </template>
          <div v-if="costEntryRejectOpen" class="modal-backdrop"><section class="modal-card compact-modal"><div class="modal-head"><div><span class="eyebrow">费用复核驳回</span><h2>驳回成本单</h2></div><button class="modal-close" @click="costEntryRejectOpen=false">×</button></div><div class="form-grid"><label class="span-2">驳回原因<textarea v-model.trim="costEntryRejectReason" rows="3" placeholder="至少填写 2 个字"></textarea></label></div><div class="form-footer"><button class="secondary" @click="costEntryRejectOpen=false">取消</button><button class="primary" @click="rejectCostEntry">确认驳回</button></div></section></div>
          <div v-if="costEntryReverseOpen" class="modal-backdrop"><section class="modal-card compact-modal"><div class="modal-head"><div><span class="eyebrow">成本冲销</span><h2>冲销成本单</h2></div><button class="modal-close" @click="costEntryReverseOpen=false">×</button></div><div class="form-grid"><label class="span-2">冲销原因<textarea v-model.trim="costEntryReverseReason" rows="3" placeholder="可留空"></textarea></label></div><div class="form-footer"><button class="secondary" @click="costEntryReverseOpen=false">取消</button><button class="primary" @click="reverseCostEntry">确认冲销</button></div></section></div>
        </section>

        <section v-else-if="page === 'costReview'" class="page-view v3-ops-page">
          <div class="page-head">
            <div><div class="eyebrow">费用复核</div><h1>费用复核</h1><p class="muted">合同付款、项目费用与人工成本结转统一一级复核，通过后计入项目成本。</p></div>
          </div>
          <div class="v3-tabs" role="tablist" aria-label="费用复核范围">
            <button type="button" :class="{ active: costReviewTab === 'pending' }" @click="costReviewTab = 'pending'; costReviewPage = 1; refreshCostReview()">待复核（{{ costReviewCounts.pending }}）</button>
            <button type="button" :class="{ active: costReviewTab === 'processed' }" @click="costReviewTab = 'processed'; costReviewPage = 1; refreshCostReview()">已处理（{{ costReviewCounts.processed }}）</button>
            <button type="button" :class="{ active: costReviewTab === 'all' }" @click="costReviewTab = 'all'; costReviewPage = 1; refreshCostReview()">全部</button>
          </div>
          <section class="card">
            <div class="section-head"><div><h2>复核清单</h2><p class="muted">共 {{ costReviewTotal }} 条</p></div><button class="secondary" @click="refreshCostReview">刷新</button></div>
            <div class="table-wrap"><table class="v3-ops-table"><thead><tr><th>单据编号</th><th>单据类型</th><th>项目</th><th>预算项</th><th>申请人</th><th>含税金额</th><th>提交时间</th><th>状态</th><th>操作</th></tr></thead><tbody><tr v-for="item in costReviewItems" :key="`${item.kind}-${item.entry_id}`"><td><button class="detail-link" @click="openCostReviewTarget(item)">{{ item.document_no }}</button></td><td>{{ item.document_label }}</td><td><strong>{{ item.project_name }}</strong><small>{{ item.project_code }}</small></td><td>{{ item.budget_item_name || '—' }}</td><td>{{ item.applicant_name }}</td><td>{{ moneyText(item.amount) }}</td><td>{{ formatDateTime(item.submitted_at) }}</td><td><span class="tag" :class="costEntryStatusClass(item.status)">{{ costEntryStatusLabel(item.status) }}</span></td><td><div class="table-actions"><button class="text-button" @click="openCostReviewTarget(item)">查看</button><button v-if="item.status === 'PENDING_REVIEW'" class="text-button" @click="costRejectTarget = item; costEntryRejectOpen = true">驳回</button><button v-if="item.status === 'PENDING_REVIEW'" class="text-button" :disabled="isCostReviewProcessing(item)" @click="approveCostReview(item)">{{ isCostReviewProcessing(item) ? "处理中…" : "通过" }}</button></div></td></tr></tbody></table></div>
            <div v-if="!costReviewItems.length" class="empty">当前没有符合条件的单据</div>
          </section>
          <div v-if="costEntryRejectOpen" class="modal-backdrop"><section class="modal-card compact-modal"><div class="modal-head"><div><span class="eyebrow">费用复核驳回</span><h2>驳回单据</h2></div><button class="modal-close" @click="costEntryRejectOpen=false">×</button></div><div class="form-grid"><label class="span-2">驳回原因<textarea v-model.trim="costEntryRejectReason" rows="3" placeholder="至少填写 2 个字"></textarea></label></div><div class="form-footer"><button class="secondary" @click="costEntryRejectOpen=false">取消</button><button class="primary" @click="costRejectTarget ? rejectCostReview(costRejectTarget) : rejectCostEntry()">确认驳回</button></div></section></div>
        </section>

        <section v-else-if="page === 'suppliers' || page === 'customers'" class="page-view v3-ops-page">
          <div class="page-head">
            <div>
              <div class="eyebrow">往来单位主数据</div>
              <h1>{{ pageTitle }}</h1>
              <p class="muted">维护往来单位核心信息、联系人、地址和银行账户。</p>
            </div>
            <div class="actions">
              <button v-if="canAction('counterparties', 'CREATE')" class="secondary" @click="openImport(page === 'suppliers' ? 'suppliers' : 'customers')">导入</button>
              <button v-if="canAction('counterparties', 'CREATE')" class="primary" @click="resetCounterpartyForm(page === 'suppliers' ? 'suppliers' : 'customers')">＋ 新增</button>
            </div>
          </div>
          <section class="card">
            <div class="section-head">
              <div>
                <h2>{{ page === "suppliers" ? "供应商列表" : "客户列表" }}</h2>
                <p class="muted">显示 {{ visibleCounterparties.length }} / {{ page === "suppliers" ? suppliers.length : customers.length }} 条记录</p>
              </div>
            </div>
            <div class="counterparty-filters">
              <label>关键词<input v-model.trim="counterpartyKeyword" type="search" placeholder="名称、编号或统一信用代码" /></label>
              <label>状态<select v-model="counterpartyStatus"><option value="">全部状态</option><option value="ACTIVE">启用</option><option value="INACTIVE">停用</option></select></label>
              <button class="secondary" @click="counterpartyKeyword = ''; counterpartyStatus = ''">重置筛选</button>
            </div>
            <div v-if="counterpartiesLoading" class="empty">正在加载…</div>
            <div v-else-if="!visibleCounterparties.length" class="empty">当前筛选范围暂无数据。</div>
            <div v-else class="table-wrap">
              <table class="v3-ops-table">
                <thead>
                  <tr>
                    <th>名称</th>
                    <th>编号</th>
                    <th>统一信用代码</th>
                    <th>联系人</th>
                    <th>联系电话</th>
                    <th>开户银行</th>
                    <th>银行账号</th>
                    <th>状态</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in visibleCounterparties" :key="item.id">
                    <td><strong>{{ item.name }}</strong><small v-if="item.short_name">{{ item.short_name }}</small></td>
                    <td>{{ item.code }}</td>
                    <td>{{ item.unified_credit_code || "—" }}</td>
                    <td>{{ item.contact_name || "—" }}</td>
                    <td>{{ item.contact_phone || "—" }}</td>
                    <td>{{ item.bank_name || "—" }}</td>
                    <td>{{ item.bank_account || "—" }}</td>
                    <td><span class="tag" :class="item.status === 'ACTIVE' ? 'success' : 'neutral'">{{ item.status === "ACTIVE" ? "启用" : "停用" }}</span></td>
                    <td>
                      <div class="table-actions">
                        <button class="text-button" @click="editCounterparty(page === 'suppliers' ? 'suppliers' : 'customers', item)">编辑</button>
                        <button class="text-button danger-text" @click="deleteCounterparty(page === 'suppliers' ? 'suppliers' : 'customers', item)">停用</button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
          <div v-if="customerFormOpen || supplierFormOpen" class="modal-backdrop">
            <section class="modal-card v3-modal" role="dialog" aria-modal="true">
              <div class="modal-head">
                <div>
                  <div class="eyebrow">往来单位表单</div>
                  <h2>{{ page === "suppliers" ? (editingSupplierId ? "编辑供应商" : "新增供应商") : (editingCustomerId ? "编辑客户" : "新增客户") }}</h2>
                </div>
                <button class="modal-close" aria-label="关闭弹窗" @click="page === 'suppliers' ? supplierFormOpen = false : customerFormOpen = false">×</button>
              </div>
              <div class="form-grid">
                <label>编号<input :value="activeCounterpartyForm.code" readonly placeholder="保存后系统自动生成" /></label>
                <label>名称<input v-model.trim="activeCounterpartyForm.name" /></label>
                <label>简称<input v-model.trim="activeCounterpartyForm.short_name" /></label>
                <label>统一信用代码<input v-model.trim="activeCounterpartyForm.unified_credit_code" /></label>
                <label>联系人<input v-model.trim="activeCounterpartyForm.contact_name" /></label>
                <label>联系电话<input v-model.trim="activeCounterpartyForm.contact_phone" /></label>
                <label>联系邮箱<input v-model.trim="activeCounterpartyForm.contact_email" /></label>
                <label>注册地址<input v-model.trim="activeCounterpartyForm.address" /></label>
                <label>办公地址<input v-model.trim="activeCounterpartyForm.office_address" /></label>
                <label>证照有效期<input v-model="activeCounterpartyForm.license_expiry_date" type="date" /></label>
                <label>开户银行<input v-model.trim="activeCounterpartyForm.bank_name" /></label>
                <label>开户支行<input v-model.trim="activeCounterpartyForm.bank_branch" /></label>
                <label>银行账号<input v-model.trim="activeCounterpartyForm.bank_account" /></label>
                <label>开票抬头<input v-model.trim="activeCounterpartyForm.invoice_title" /></label>
                <label>纳税人识别号<input v-model.trim="activeCounterpartyForm.taxpayer_id" /></label>
                <label>开票地址<input v-model.trim="activeCounterpartyForm.invoice_address" /></label>
                <label>开票电话<input v-model.trim="activeCounterpartyForm.invoice_phone" /></label>
                <label>
                  状态
                  <select v-model="activeCounterpartyForm.status">
                    <option value="ACTIVE">启用</option>
                    <option value="INACTIVE">停用</option>
                  </select>
                </label>
                <label class="span-2">备注<textarea v-model.trim="activeCounterpartyForm.notes" rows="3"></textarea></label>
              </div>
              <div class="form-footer">
                <button class="secondary" @click="page === 'suppliers' ? supplierFormOpen = false : customerFormOpen = false">取消</button>
                <button class="primary" @click="saveCounterparty(page === 'suppliers' ? 'suppliers' : 'customers')">保存</button>
              </div>
            </section>
          </div>
        </section>

        <section v-else-if="page === 'projectBoard'" class="page-view v3-ops-page">
          <div class="page-head">
            <div>
              <div class="eyebrow">项目经营看板</div>
              <h1>项目看板</h1>
              <p class="muted">按项目汇总合同、收付款和毛利，并提示应收应付预警。</p>
            </div>
          </div>
          <section class="card v3-filter-card">
            <div class="v3-filters board-filters">
              <div class="scope-switch">
                <button type="button" :class="{ active: boardDataScope === 'OWNED' }" @click="changeBoardDataScope('OWNED')">我负责的</button>
                <button type="button" :class="{ active: boardDataScope === 'ALL' }" @click="changeBoardDataScope('ALL')">全部项目</button>
              </div>
              <label>
                项目
                <select v-model.number="boardFilterProject" :disabled="boardProjectOptionsLoading">
                  <option :value="0">全部项目</option>
                  <option v-for="item in boardProjectOptions" :key="item.id" :value="item.id">
                    {{ item.name }}
                  </option>
                </select>
              </label>
              <label>
                项目大类
                <select v-model="boardFilterType">
                  <option value="">全部大类</option>
                  <option v-for="option in projectCategoryOptions" :key="option.value" :value="option.value">
                    {{ option.label }}
                  </option>
                </select>
              </label>
              <label>
                状态
                <select v-model="boardFilterStatus">
                  <option value="">全部状态</option>
                  <option v-for="option in activeConfigOptions('project_status')" :key="option.value" :value="option.value">
                    {{ option.label }}
                  </option>
                </select>
              </label>
              <label>
                所属部门
                <select v-model.number="boardFilterDepartment">
                  <option :value="0">全部部门</option>
                  <option v-for="item in projectDepartmentOptions" :key="item.id" :value="item.id">
                    {{ item.path || item.name }}
                  </option>
                </select>
              </label>
              <label>
                负责人
                <select v-model.number="boardFilterOwner">
                  <option :value="0">全部负责人</option>
                  <option v-for="person in demoUsers" :key="person.id" :value="person.id">
                    {{ person.name }}
                  </option>
                </select>
              </label>
              <label>
                客户
                <select v-model.number="boardFilterCustomer">
                  <option :value="0">全部客户</option>
                  <option v-for="item in customers" :key="item.id" :value="item.id">
                    {{ item.name }}
                  </option>
                </select>
              </label>
              <div class="v3-filter-actions">
                <button class="primary" @click="refreshProjectBoard">查询</button>
                <button class="secondary" @click="exportProjectBoard">导出</button>
              </div>
            </div>
          </section>
          <div v-if="boardLoading" class="card empty">正在加载项目看板…</div>
          <section v-else class="card">
            <div class="section-head">
              <div>
                <h2>项目经营汇总</h2>
                <p class="muted">共 {{ projectBoardRows.length }} 个项目</p>
              </div>
            </div>
            <div class="board-kpi-row">
              <article><span>合同收入</span><strong>{{ moneyText(boardTotals.contract_income) }}</strong></article>
              <article><span>合同成本</span><strong>{{ moneyText(boardTotals.contract_expense) }}</strong></article>
              <article><span>已收</span><strong>{{ moneyText(boardTotals.received) }}</strong></article>
              <article><span>已付</span><strong>{{ moneyText(boardTotals.paid) }}</strong></article>
              <article><span>应收</span><strong>{{ moneyText(boardTotals.receivable) }}</strong></article>
              <article><span>应付</span><strong>{{ moneyText(boardTotals.payable) }}</strong></article>
              <article><span>毛利</span><strong>{{ moneyText(boardTotals.gross_profit) }}</strong></article>
              <article><span>毛利率</span><strong>{{ boardMarginRate }}</strong></article>
            </div>
            <div class="board-kpi-row board-cost-kpi-row">
              <article><span>已发生人天</span><strong>{{ formatProjectDays(boardTotals.actual_days) }} 天</strong><small>仅展示工时事实，不作为预算项</small></article>
              <article><span>人工费用</span><strong>{{ moneyText(boardTotals.personnel_cost) }}</strong><small>已复核通过的人工成本结转单</small></article>
              <article><span>项目费用</span><strong>{{ moneyText(boardTotals.actual_expense_cost) }}</strong><small>费用单确认成本</small></article>
              <article><span>实际总成本</span><strong>{{ moneyText(boardTotals.actual_cost) }}</strong><small>总预算 {{ moneyText(boardTotals.budget_cost) }}</small></article>
              <article><span>总预算使用率</span><strong>{{ boardCostRate }}</strong><small>总成本 / 总预算</small></article>
              <article><span>非人工预算使用率</span><strong>{{ boardExpenseRate }}</strong><small>剩余 {{ moneyText(boardTotals.expense_budget_remaining) }}</small></article>
            </div>
            <div class="board-chart-grid">
              <section class="card board-chart-card">
                <div class="section-head">
                  <div>
                    <h2>收支对比</h2>
                    <p class="muted">按项目对比已收与已付</p>
                  </div>
                </div>
                <div ref="boardChartEl" class="report-chart"></div>
              </section>
              <section class="card board-chart-card">
                <div class="section-head">
                  <div>
                    <h2>项目毛利排行</h2>
                    <p class="muted">正负毛利按颜色区分</p>
                  </div>
                </div>
                <div ref="boardProfitChartEl" class="report-chart"></div>
              </section>
              <section class="card board-chart-card">
                <div class="section-head"><div><h2>收付款趋势</h2><p class="muted">近 6 个月已审批收付款</p></div></div>
                <div ref="boardTrendChartEl" class="report-chart"></div>
              </section>
              <section class="card board-chart-card">
                <div class="section-head"><div><h2>应收账龄</h2><p class="muted">按查询日统计已到期未收阶段</p></div></div>
                <div ref="boardReceivableAgingChartEl" class="report-chart"></div>
              </section>
              <section class="card board-chart-card">
                <div class="section-head"><div><h2>应付账龄</h2><p class="muted">按查询日统计已到期未付阶段</p></div></div>
                <div ref="boardPayableAgingChartEl" class="report-chart"></div>
              </section>
            </div>
            <section v-if="projectBoardInsightsData?.warning_items.length" class="board-warning-panel">
              <div class="section-head"><div><h2>预警明细</h2><p class="muted">点击来源项目可继续查看合同阶段或单据</p></div><span class="tag warning">{{ projectBoardInsightsData.warning_items.length }} 项</span></div>
              <div class="board-warning-list"><button v-for="(warning, index) in projectBoardInsightsData.warning_items.slice(0, 8)" :key="`${warning.title}-${warning.source_id || warning.project_id || index}`" class="board-warning-item" @click="openProjectBoardWarning(warning)"><span class="analysis-warning-icon" :class="analysisWarningClass(warning.level)">{{ warning.level === 'CRITICAL' ? '!' : warning.level === 'WARNING' ? '△' : 'i' }}</span><span><strong>{{ warning.title }}</strong><small>{{ warning.detail }}</small></span><span class="text-button">查看</span></button></div>
            </section>
            <div v-if="!projectBoardRows.length" class="empty">当前范围暂无项目数据。</div>
            <div v-else class="table-wrap">
              <table class="v3-ops-table board-table">
                <thead>
                  <tr>
                    <th>项目</th>
                    <th>负责人</th>
                    <th>已发生人天</th>
                    <th>人员成本</th>
                    <th>项目费用</th>
                    <th>合同收入</th>
                    <th>合同成本</th>
                    <th>已收</th>
                    <th>已付</th>
                    <th>应收</th>
                    <th>应付</th>
                    <th>毛利</th>
                    <th>预警</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in projectBoardRows" :key="item.id" @click="openProjectDetail({ id: item.id } as Project)">
                    <td><strong>{{ item.name }}</strong><small>{{ item.code }}</small></td>
                    <td>{{ item.owner_name }}</td>
                    <td>{{ formatProjectDays(item.actual_days) }} 天</td>
                    <td>{{ moneyText(item.personnel_cost) }}</td>
                    <td>{{ moneyText(item.actual_expense_cost) }}</td>
                    <td>{{ moneyText(item.contract_income) }}</td>
                    <td>{{ moneyText(item.contract_expense) }}</td>
                    <td>{{ moneyText(item.received) }}</td>
                    <td>{{ moneyText(item.paid) }}</td>
                    <td>{{ moneyText(item.receivable) }}</td>
                    <td>{{ moneyText(item.payable) }}</td>
                    <td><b :class="item.gross_profit >= 0 ? 'profit-positive' : 'profit-negative'">{{ moneyText(item.gross_profit) }}</b></td>
                    <td><span v-if="item.warning" class="tag warning">{{ item.warning }}</span><span v-else>—</span></td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
        </section>

        <section v-else-if="page === 'approvalPositions'" class="page-view approval-config-page">
          <div class="page-head approval-position-head"><div><div class="eyebrow">审批岗位</div><h1>审批岗位</h1><p class="muted">岗位决定业务流转给谁，与菜单角色分开配置；变更只影响后续新提交。</p></div><button class="secondary compact-button" @click="refreshApprovalPositions">刷新</button></div>
          <section class="position-overview" aria-label="审批岗位配置概况">
            <div><span>岗位总数</span><strong>{{ approvalPositionSummary.total }}</strong></div>
            <div><span>启用岗位</span><strong>{{ approvalPositionSummary.active }}</strong></div>
            <div><span>已配置岗位</span><strong>{{ approvalPositionSummary.configured }}</strong></div>
            <div><span>成员人次</span><strong>{{ approvalPositionSummary.assignments }}</strong></div>
          </section>
          <section class="position-roster">
            <header class="position-roster-head"><span>审批岗位</span><span>岗位职责</span><span>岗位成员</span><span>配置状态</span><span>操作</span></header>
            <article v-for="item in approvalPositions" :key="item.id" class="position-roster-row">
              <div class="position-identity">
                <i :class="item.status === 'ACTIVE' ? 'active' : 'inactive'"></i>
                <span><strong>{{ item.name }}</strong><small>{{ item.code }}</small></span>
              </div>
              <p>{{ item.description || '暂无岗位说明' }}</p>
              <div class="position-member-list">
                <span v-for="name in item.member_names" :key="name"><i>{{ name.slice(0, 1) }}</i>{{ name }}</span>
                <small v-if="!item.member_names.length">尚未配置人员</small>
              </div>
              <div class="position-config-state">
                <span class="tag" :class="item.status !== 'ACTIVE' ? 'neutral' : item.member_ids.length ? 'success' : 'warning'">{{ item.status !== 'ACTIVE' ? '已停用' : item.member_ids.length ? `已配置 ${item.member_ids.length} 人` : '待配置' }}</span>
              </div>
              <button v-if="canAction('approval_positions', 'CONFIGURE')" class="secondary compact-button" @click="editApprovalPosition(item)">配置成员</button>
              <span v-else class="muted">只读</span>
            </article>
            <div v-if="!approvalPositions.length" class="empty">暂无审批岗位</div>
          </section>
          <div v-if="positionFormOpen" class="modal-backdrop"><section class="modal-card position-modal"><div class="modal-head"><div><span class="eyebrow">岗位成员</span><h2>配置{{ editingPosition?.name }}</h2><p class="muted">保存后仅影响后续提交的新单据</p></div><button class="modal-close" aria-label="关闭" @click="positionFormOpen=false">×</button></div><div class="position-basic-form"><label>岗位名称<input v-model.trim="positionForm.name" /></label><label>状态<select v-model="positionForm.status"><option value="ACTIVE">启用</option><option value="INACTIVE">停用</option></select></label><label class="span-2">岗位说明<textarea v-model.trim="positionForm.description" rows="2"></textarea></label></div><div class="member-picker"><div class="member-picker-head"><div><strong>岗位成员</strong><p class="muted">人员来自飞书组织架构；或签岗位任一成员处理后即完成该节点。</p></div><span>{{ positionForm.member_ids.length }} 人已选</span></div><label class="member-search"><span>筛选人员</span><input v-model.trim="positionMemberKeyword" placeholder="输入姓名或部门" /></label><div class="member-check-grid"><label v-for="person in filteredPositionUsers" :key="person.id" :class="{ selected: positionForm.member_ids.includes(person.id) }"><input v-model="positionForm.member_ids" type="checkbox" :value="person.id" /><i>{{ person.name.slice(0, 1) }}</i><span><strong>{{ person.name }}</strong><small>{{ person.department_path || person.department_name || '未同步部门' }}</small></span></label><div v-if="!filteredPositionUsers.length" class="empty compact-empty">没有匹配的组织人员</div></div></div><div class="form-footer"><button class="secondary" @click="positionFormOpen=false">取消</button><button class="primary" @click="saveApprovalPosition">保存岗位配置</button></div></section></div>
        </section>

        <section
          v-else-if="page === 'adminPermissions'"
          class="page-view rbac-admin-page"
        >
          <div class="page-head rbac-page-head">
            <div>
              <div class="eyebrow">系统管理 / 权限控制</div>
              <h1>权限管理</h1>
              <p class="muted">用角色统一管理菜单、业务操作和数据访问范围。</p>
            </div>
            <div class="actions">
              <button class="secondary" @click="queryAdminPermissions">刷新权限</button>
              <button class="primary" @click="openRbacRoleForm()">＋ 新建角色</button>
            </div>
          </div>
          <div class="rbac-workspace">
            <aside class="rbac-role-panel">
              <div class="rbac-panel-head">
                <div><span class="eyebrow">角色列表</span><h2>角色</h2></div>
                <span class="tag teal">{{ rbacRoles.length }}</span>
              </div>
              <button
                v-for="role in rbacRoles"
                :key="role.id"
                class="rbac-role-item"
                :class="{ active: rbacAccessTab === 'roles' && rbacActiveRoleId === role.id }"
                @click="rbacAccessTab = 'roles'; selectRbacRole(role.id)"
              >
                <span class="rbac-role-icon">{{ role.is_builtin ? '内' : '自' }}</span>
                <span class="rbac-role-copy"><strong>{{ role.name }}</strong><small>{{ role.user_count }} 人 · {{ role.menu_count }} 个菜单</small></span>
                <span v-if="!role.is_active" class="tag gray">停用</span>
              </button>
              <div v-if="!rbacRoles.length" class="empty compact-empty">暂无角色</div>
            </aside>
            <main class="rbac-main-panel">
              <div class="rbac-tabs" role="tablist">
                <button :class="{ active: rbacAccessTab === 'roles' }" @click="rbacAccessTab = 'roles'">角色权限</button>
                <button :class="{ active: rbacAccessTab === 'users' }" @click="rbacAccessTab = 'users'">人员授权</button>
              </div>
              <template v-if="rbacAccessTab === 'roles'">
                <div v-if="rbacRoleById(rbacActiveRoleId)" class="rbac-detail-head">
                  <div><div class="eyebrow">{{ rbacRoleById(rbacActiveRoleId)?.is_builtin ? '内置角色' : '自定义角色' }}</div><h2>{{ rbacRoleById(rbacActiveRoleId)?.name }}</h2><p class="muted">{{ rbacRoleById(rbacActiveRoleId)?.description || '暂无角色说明' }}</p></div>
                  <div class="actions"><button class="secondary" @click="openRbacRoleForm(rbacRoleById(rbacActiveRoleId) || undefined)">编辑信息</button><button class="primary" :disabled="rbacRoleById(rbacActiveRoleId)?.is_builtin || rbacRoleSaving" @click="saveRbacRolePermissions">{{ rbacRoleSaving ? '保存中…' : '保存权限' }}</button></div>
                </div>
                <div v-if="rbacRoleLoading" class="empty">正在读取角色权限…</div>
                <div v-else-if="!rbacRoleById(rbacActiveRoleId)" class="empty">请选择一个角色</div>
                <div v-else class="rbac-permission-table-wrap">
                  <div class="rbac-table-caption"><div><strong>菜单与操作权限</strong><span>勾选查看权限后，再按需开放新增、编辑、审批、导出等业务操作。</span></div><span class="tag gray">{{ rbacRoleById(rbacActiveRoleId)?.is_builtin ? '内置角色只读' : '可编辑' }}</span></div>
                  <div class="rbac-permission-row rbac-permission-header"><span>菜单资源</span><span>操作权限</span><span>数据访问范围</span></div>
                  <div v-for="menu in rbacMenus" :key="menu.code" class="rbac-permission-row">
                    <div class="rbac-menu-name"><strong>{{ menu.label }}</strong><small>可配置 {{ menu.actions.length }} 项操作</small></div>
                    <div class="rbac-action-list">
                      <label v-for="action in menu.actions" :key="action" class="rbac-action-option"><input type="checkbox" :checked="rbacHasAction(menu.code, action)" :disabled="rbacRoleById(rbacActiveRoleId)?.is_builtin" @change="toggleRbacAction(menu, action)" /><span>{{ rbacActionLabels[action] || '其他操作' }}</span></label>
                    </div>
                    <div v-if="rbacHasAction(menu.code, 'VIEW')" class="rbac-scope-fields">
                      <select :value="rbacScopeRow(menu.code).scope_type" :disabled="rbacRoleById(rbacActiveRoleId)?.is_builtin" @change="setRbacScope(menu.code, String(($event.target as HTMLSelectElement).value))">
                        <option value="SELF">仅本人</option><option value="OWNED_PROJECTS">负责项目</option><option value="DEPARTMENT_AND_CHILDREN">本部门及下级</option><option value="ALL">全部数据</option>
                      </select>
                      <select v-if="rbacScopeRow(menu.code).scope_type === 'DEPARTMENT_AND_CHILDREN'" :value="rbacScopeRow(menu.code).department_id || 0" :disabled="rbacRoleById(rbacActiveRoleId)?.is_builtin" @change="setRbacScopeDepartment(menu.code, Number(($event.target as HTMLSelectElement).value))">
                        <option value="0" disabled>选择部门</option><option v-for="department in projectDepartmentOptions" :key="department.id" :value="department.id">{{ department.path || department.name }}</option>
                      </select>
                    </div>
                    <span v-else class="muted">未授权查看</span>
                  </div>
                </div>
              </template>
              <template v-else>
                <div class="rbac-detail-head">
                  <div><div class="eyebrow">组织人员</div><h2>人员授权</h2><p class="muted">人员来自飞书组织架构；一个人可以绑定多个角色，权限按并集生效。</p></div>
                  <div class="rbac-user-search"><input v-model.trim="rbacUserKeyword" placeholder="搜索姓名或邮箱" @keyup.enter="queryAdminPermissions" /><button class="secondary" @click="queryAdminPermissions">查询</button></div>
                </div>
                <div class="rbac-user-table-wrap">
                  <table class="rbac-user-table"><thead><tr><th>人员</th><th>部门</th><th>已分配角色</th><th>数据范围</th><th>操作</th></tr></thead><tbody>
                    <tr v-for="item in rbacUserRoles" :key="item.user_id"><td><strong>{{ item.user_name }}</strong><small>{{ item.is_system_admin ? '系统管理员' : item.employment_status === 'ACTIVE' ? '飞书在职' : '已停用' }}</small></td><td>{{ item.department_path }}</td><td><span v-if="item.is_system_admin" class="tag teal">系统管理员</span><span v-else-if="item.role_names.length" v-for="roleName in item.role_names" :key="roleName" class="tag gray rbac-role-tag">{{ roleName }}</span><span v-else class="muted">未授权</span></td><td><span v-if="item.is_system_admin" class="tag teal">全部数据</span><span v-else-if="item.data_scopes.projects" class="tag gray">{{ rbacScopeLabels[item.data_scopes.projects] || '未配置' }}</span><span v-else class="muted">未配置</span></td><td><div class="table-actions"><button class="text-button" :disabled="item.is_system_admin" @click="openRbacUserRoleForm(item)">配置角色</button><button class="text-button" @click="viewRbacEffectivePermissions(item)">生效权限</button></div></td></tr>
                  </tbody></table>
                  <div v-if="!rbacUserRoles.length" class="empty">没有匹配的飞书组织人员</div>
                </div>
              </template>
            </main>
          </div>
          <div v-if="rbacRoleFormOpen" class="modal-backdrop"><section class="modal-card rbac-modal" role="dialog" aria-modal="true"><div class="modal-head"><div><span class="eyebrow">角色信息</span><h2>{{ rbacRoleEditingId ? '编辑角色信息' : '新建自定义角色' }}</h2></div><button class="modal-close" @click="resetRbacRoleForm">×</button></div><label>角色名称<input v-model.trim="rbacRoleForm.name" placeholder="例如 研发部经营查看者" /></label><label>角色说明<textarea v-model.trim="rbacRoleForm.description" rows="3" placeholder="说明该角色的职责和授权边界"></textarea></label><label class="check-line"><input v-model="rbacRoleForm.is_active" type="checkbox" />启用角色</label><div class="form-footer"><button class="secondary" @click="resetRbacRoleForm">取消</button><button class="primary" :disabled="rbacRoleSaving" @click="saveRbacRole">{{ rbacRoleSaving ? '保存中…' : '保存角色' }}</button></div></section></div>
          <div v-if="rbacUserRoleFormOpen" class="modal-backdrop"><section class="modal-card rbac-modal" role="dialog" aria-modal="true"><div class="modal-head"><div><span class="eyebrow">人员授权</span><h2>配置人员角色</h2><p class="muted">{{ rbacUserRoles.find((item) => item.user_id === rbacUserRoleForm.user_id)?.user_name }}</p></div><button class="modal-close" @click="resetRbacUserRoleForm">×</button></div><div class="rbac-role-check-grid"><label v-for="role in rbacRoles.filter((item) => item.is_active)" :key="role.id" class="rbac-role-check"><input v-model="rbacUserRoleForm.role_ids" type="checkbox" :value="role.id" /><span><strong>{{ role.name }}</strong><small>{{ role.description || '暂无说明' }}</small></span></label></div><section class="admin-scope-panel"><div><strong>数据访问范围覆盖</strong><p>保存后会覆盖所选角色在业务资源上的默认范围。</p></div><div class="admin-scope-fields"><label>范围<select v-model="rbacUserRoleForm.scope_type"><option value="SELF">仅本人</option><option value="OWNED_PROJECTS">负责项目</option><option value="DEPARTMENT_AND_CHILDREN">本部门及下级</option><option value="ALL">全部数据</option></select></label><label v-if="rbacUserRoleForm.scope_type === 'DEPARTMENT_AND_CHILDREN'">部门<select v-model.number="rbacUserRoleForm.scope_department_id"><option :value="null" disabled>请选择部门</option><option v-for="department in projectDepartmentOptions" :key="department.id" :value="department.id">{{ department.path || department.name }}</option></select></label></div></section><div class="form-footer"><button class="secondary" @click="resetRbacUserRoleForm">取消</button><button class="primary" :disabled="rbacUserRoleSaving" @click="saveRbacUserRoles">{{ rbacUserRoleSaving ? '保存中…' : '保存授权' }}</button></div></section></div>
          <div v-if="rbacEffectiveOpen" class="modal-backdrop"><section class="modal-card rbac-effective-modal" role="dialog" aria-modal="true"><div class="modal-head"><div><span class="eyebrow">生效权限</span><h2>{{ rbacEffective?.user_name || '生效权限' }}</h2><p class="muted">展示权限来源、操作权限和数据范围。</p></div><button class="modal-close" @click="rbacEffectiveOpen = false">×</button></div><div v-if="rbacEffectiveLoading" class="empty">正在计算生效权限…</div><div v-else class="effective-permission-list"><div v-for="menu in rbacEffective?.menus || []" :key="menu.menu_code" class="effective-permission-row"><div><strong>{{ menu.label }}</strong><small>{{ menu.source_roles.join('、') || '系统规则' }}</small></div><div><span v-for="action in menu.actions" :key="action" class="tag teal">{{ rbacActionLabels[action] || '其他操作' }}</span><span v-if="menu.scope_type" class="tag gray">{{ rbacScopeLabels[menu.scope_type] || '未配置' }}</span></div></div><div v-if="!rbacEffective?.menus.length" class="empty">当前没有后台权限</div></div></section></div>
        </section>
        <section
          v-else-if="false && page === 'adminPermissions'"
          class="page-view admin-permissions-page"
        >
          <div class="page-head">
            <div>
              <div class="eyebrow">系统管理 / 权限控制</div>
              <h1>权限管理</h1>
              <p class="muted">
                只维护已加入管理的人员，并配置他们可以查看和操作的菜单。
              </p>
            </div>
            <div class="actions">
              <button
                class="secondary"
                @click="go('integrations')"
                v-if="canManage('integrations')"
              >
                集成与通知</button
              ><button class="secondary" @click="queryAdminPermissions">
                查询</button
              ><button
                class="primary"
                :disabled="!adminPermissionAvailableUsers.length"
                @click="openAdminPermissionForm"
              >
                ＋ 添加管理员
              </button>
            </div>
          </div>
          <section class="card admin-permission-filter-card">
            <div class="admin-permission-filter">
              <label
                >搜索已加入人员<input
                  v-model.trim="adminPermissionKeyword"
                  type="search"
                  placeholder="按姓名或邮箱搜索"
                  @keyup.enter="queryAdminPermissions" /></label
              ><button class="primary" @click="queryAdminPermissions">
                查询
              </button>
            </div>
            <p class="form-helper">
              未加入管理权限的组织人员不会显示在此列表。勾选菜单后保存即可授予查看和操作权限。
            </p>
          </section>
          <section class="card admin-permission-list-card">
            <div class="section-head">
              <div>
                <h2>已加入管理的人员</h2>
                <p class="muted">共 {{ adminPermissions.length }} 名管理员</p>
              </div>
              <span class="tag teal">仅显示已配置人员</span>
            </div>
            <div v-if="adminPermissionLoading" class="empty">
              正在读取管理员权限…
            </div>
            <div v-else-if="!adminPermissions.length" class="empty">
              <h2>还没有加入管理的人员</h2>
              <p>点击“添加管理员”，从飞书组织架构中选择人员。</p>
              <button
                class="primary"
                :disabled="!adminPermissionAvailableUsers.length"
                @click="openAdminPermissionForm"
              >
                添加第一位管理员
              </button>
            </div>
            <div v-else class="table-wrap">
              <table class="admin-permission-table">
                <thead>
                  <tr>
                    <th>人员</th>
                    <th>可见菜单与操作权限</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in adminPermissions" :key="item.user_id">
                    <td class="admin-permission-person">
                      <strong>{{ item.user_name }}</strong
                      ><small>{{ item.department_name }}</small
                      ><span v-if="item.is_system_admin" class="tag teal"
                        >系统管理员</span
                      >
                    </td>
                    <td>
                      <div class="permission-menu-list">
                        <label
                          v-for="permission in permissionLabels"
                          :key="permission.key"
                          class="permission-menu-option"
                          ><input
                            v-model="item[permission.field]"
                            type="checkbox"
                            :disabled="item.is_system_admin"
                          /><span>{{ permission.label }}</span></label
                        >
                      </div>
                      <div class="project-data-scope-editor">
                        <label>
                          项目数据范围
                          <select
                            v-model="item.project_data_scope"
                            :disabled="item.is_system_admin"
                            @change="
                              item.project_data_scope !== 'DEPARTMENT' &&
                              (item.scope_department_id = null)
                            "
                          >
                            <option value="OWNED">仅本人负责项目</option>
                            <option value="DEPARTMENT">
                              指定部门及下级部门
                            </option>
                            <option value="ALL">全部项目</option>
                          </select>
                        </label>
                        <label v-if="item.project_data_scope === 'DEPARTMENT'">
                          数据部门
                          <select
                            v-model.number="item.scope_department_id"
                            :disabled="item.is_system_admin"
                          >
                            <option :value="null" disabled>请选择部门</option>
                            <option
                              v-for="department in projectDepartmentOptions"
                              :key="department.id"
                              :value="department.id"
                            >
                              {{ department.path || department.name }}
                            </option>
                          </select>
                        </label>
                      </div>
                    </td>
                    <td>
                      <div class="table-actions">
                        <button
                          class="secondary permission-save"
                          :disabled="
                            item.is_system_admin ||
                            adminPermissionSavingId === item.user_id
                          "
                          @click="saveAdminPermission(item)"
                        >
                          {{
                            adminPermissionSavingId === item.user_id
                              ? "保存中…"
                              : "保存权限"
                          }}</button
                        ><button
                          class="text-button danger-button"
                          :disabled="
                            item.is_system_admin ||
                            adminPermissionSavingId === item.user_id
                          "
                          @click="clearAdminPermission(item)"
                        >
                          移除
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
          <div v-if="adminPermissionFormOpen" class="modal-backdrop">
            <section
              class="modal-card admin-permission-modal"
              role="dialog"
              aria-modal="true"
              aria-labelledby="admin-permission-modal-title"
            >
              <div class="modal-head">
                <div>
                  <div class="eyebrow">添加管理员</div>
                  <h2 id="admin-permission-modal-title">添加管理员</h2>
                  <p class="muted">
                    从已同步的飞书组织架构选择人员，并设置可以查看和操作的菜单。
                  </p>
                </div>
                <button
                  class="modal-close"
                  aria-label="关闭弹窗"
                  @click="resetAdminPermissionForm"
                >
                  ×
                </button>
              </div>
              <label
                >选择人员<select v-model.number="adminPermissionForm.user_id">
                  <option :value="0" disabled>请选择组织人员</option>
                  <option
                    v-for="person in adminPermissionAvailableUsers"
                    :key="person.id"
                    :value="person.id"
                  >
                    {{ person.name }} · {{ person.department_name }}
                  </option>
                </select></label
              >
              <div class="permission-menu-grid">
                <label
                  v-for="permission in permissionLabels"
                  :key="permission.key"
                  class="permission-menu-card"
                  ><input
                    v-model="adminPermissionForm[permission.field]"
                    type="checkbox"
                  /><span
                    ><strong>{{ permission.label }}</strong
                    ><small>允许查看并操作该管理菜单</small></span
                  ></label
                >
              </div>
              <section class="admin-scope-panel">
                <div>
                  <strong>项目数据范围</strong>
                  <p>控制项目列表、项目看板和经营数据可查看的范围。</p>
                </div>
                <div class="admin-scope-fields">
                  <label>
                    数据范围
                    <select
                      v-model="adminPermissionForm.project_data_scope"
                      @change="
                        adminPermissionForm.project_data_scope !==
                          'DEPARTMENT' &&
                        (adminPermissionForm.scope_department_id = null)
                      "
                    >
                      <option value="OWNED">仅本人负责项目</option>
                      <option value="DEPARTMENT">指定部门及下级部门</option>
                      <option value="ALL">全部项目</option>
                    </select>
                  </label>
                  <label
                    v-if="
                      adminPermissionForm.project_data_scope === 'DEPARTMENT'
                    "
                  >
                    数据部门
                    <select
                      v-model.number="adminPermissionForm.scope_department_id"
                    >
                      <option :value="null" disabled>请选择部门</option>
                      <option
                        v-for="department in projectDepartmentOptions"
                        :key="department.id"
                        :value="department.id"
                      >
                        {{ department.path || department.name }}
                      </option>
                    </select>
                  </label>
                </div>
              </section>
              <div class="form-footer">
                <button class="secondary" @click="resetAdminPermissionForm">
                  取消</button
                ><button class="primary" @click="saveNewAdminPermission">
                  保存管理员
                </button>
              </div>
            </section>
          </div>
        </section>
        <section v-else-if="page === 'integrations'" class="page-view integration-page">
          <div class="page-head integration-page-head">
            <div>
              <div class="eyebrow">系统管理 / 飞书中心</div>
              <h1>集成与通知</h1>
              <p class="muted">统一维护飞书连接、组织架构同步和业务提醒。</p>
            </div>
            <div class="integration-head-status"><span class="integration-status-dot" :class="integrationHealth.notification === 'app' ? 'ok' : 'error'"></span><div><strong>{{ notificationHealthLabel(integrationHealth.notification) }}</strong><small>{{ directoryHealthLabel(integrationHealth.directory) }}</small></div></div>
            <div class="actions">
              <button class="secondary" @click="queryIntegrationOverview">刷新数据</button>
              <button class="primary" @click="syncOrgUsers">同步组织架构</button>
            </div>
          </div>
          <section class="integration-kpi-grid">
            <article class="card integration-kpi integration-kpi-connection"><div class="integration-kpi-head"><span>飞书连接</span><span class="integration-kpi-mark"></span></div><strong class="integration-kpi-status">{{ notificationHealthLabel(integrationHealth.notification) }}</strong><small>{{ integrationHealth.mode === 'mock' ? '当前为模拟模式' : '应用连接正常' }}</small></article>
            <article class="card integration-kpi"><div class="integration-kpi-head"><span>组织成员</span><span class="integration-kpi-index">01</span></div><strong>{{ integrationOverview?.summary.member_count ?? demoUsers.length }}</strong><small>已同步成员</small></article>
            <article class="card integration-kpi"><div class="integration-kpi-head"><span>组织部门</span><span class="integration-kpi-index">02</span></div><strong>{{ integrationOverview?.summary.department_count ?? departments.length }}</strong><small>当前部门数量</small></article>
            <article class="card integration-kpi"><div class="integration-kpi-head"><span>今日发送</span><span class="integration-kpi-index">03</span></div><strong>{{ integrationOverview?.summary.today_sent_count ?? 0 }}</strong><small>累计成功 {{ integrationOverview?.summary.sent_count ?? 0 }} 条</small></article>
            <article class="card integration-kpi"><div class="integration-kpi-head"><span>待重试</span><span class="integration-kpi-index">04</span></div><strong :class="(integrationOverview?.summary.retry_count || 0) ? 'negative-number' : 'positive-number'">{{ integrationOverview?.summary.retry_count ?? 0 }}</strong><small>{{ (integrationOverview?.summary.retry_count || 0) ? '请及时处理失败记录' : '发送队列正常' }}</small></article>
            <article class="card integration-kpi"><div class="integration-kpi-head"><span>最近同步</span><span class="integration-kpi-index">05</span></div><strong class="integration-kpi-time">{{ formatDateTime(integrationOverview?.sync_logs?.[0]?.created_at) || '暂无记录' }}</strong><small>同步记录可点击查看详情</small></article>
          </section>
          <nav class="integration-section-tabs" aria-label="集成管理视图">
            <button type="button" :class="{ active: integrationView === 'overview' }" @click="integrationView = 'overview'"><span class="tab-title">集成概况</span><small>连接与策略</small></button>
            <button type="button" :class="{ active: integrationView === 'notifications' }" @click="integrationView = 'notifications'"><span class="tab-title">通知中心</span><span class="integration-tab-count">{{ integrationOverview?.notification_total ?? 0 }}</span><small>发送记录与重试</small></button>
          </nav>
          <template v-if="integrationView === 'overview'">
          <div class="two-columns integration-overview-grid">
            <section class="card integration-sync-card">
              <div class="section-head"><div><span class="integration-section-label">组织目录</span><h2>组织架构同步</h2><p class="muted">从飞书读取成员和部门，保存为本地业务快照。</p></div><span class="tag teal">{{ integrationOverview?.summary.member_count ?? demoUsers.length }} 人</span></div>
              <div class="integration-sync-current"><div class="integration-sync-current-info"><span class="integration-status-dot" :class="integrationHealth.directory === 'app-configured' ? 'ok' : 'error'"></span><div><small>当前数据来源</small><strong>{{ directoryHealthLabel(integrationHealth.directory) }}</strong><span>{{ syncSummary || '尚未执行本次同步' }}</span></div></div><button class="primary" @click="syncOrgUsers">立即同步</button></div>
              <div class="integration-sync-metrics"><div><strong>{{ integrationOverview?.summary.member_count ?? demoUsers.length }}</strong><span>成员</span></div><div><strong>{{ integrationOverview?.summary.department_count ?? departments.length }}</strong><span>部门</span></div><div><strong>{{ integrationSyncTotal }}</strong><span>同步记录</span></div></div>
              <div class="integration-timeline-head"><strong>最近同步</strong><span>点击记录查看详情</span></div>
              <div v-if="!integrationOverview?.sync_logs.length" class="empty">暂无组织同步记录。</div>
              <div v-else class="integration-sync-list"><div v-for="item in integrationOverview.sync_logs" :key="item.id" class="integration-sync-row integration-sync-row-clickable" role="button" tabindex="0" @click="openIntegrationSync(item)" @keydown.enter="openIntegrationSync(item)"><span class="integration-status-dot" :class="item.status === 'SUCCESS' || item.status === 'MOCK' ? 'ok' : 'error'"></span><div class="integration-sync-content"><div class="integration-sync-row-head"><strong>{{ item.status === 'MOCK' ? '演示组织架构' : item.status === 'SUCCESS' ? '飞书组织架构' : '同步失败' }}</strong><span class="tag" :class="item.status === 'SUCCESS' || item.status === 'MOCK' ? 'success' : 'danger'">{{ item.status === 'SUCCESS' || item.status === 'MOCK' ? '完成' : '失败' }}</span></div><small>{{ formatDateTime(item.created_at) }} · {{ item.user_count }} 人 · {{ item.department_count }} 部门</small><small>新增人员 {{ item.added_user_count }} · 更新人员 {{ item.updated_user_count }} · 新增部门 {{ item.added_department_count }} · 更新部门 {{ item.updated_department_count }}</small><span v-if="item.error_message" class="integration-error-text">{{ item.error_message }}</span></div></div></div>
              <div v-if="integrationSyncTotal" class="admin-pagination integration-sync-pagination"><span>第 {{ integrationSyncPage }} / {{ integrationSyncPageCount }} 页 · 共 {{ integrationSyncTotal }} 次</span><div class="admin-pagination-actions"><button class="secondary" :disabled="integrationSyncPage <= 1" @click="changeIntegrationSyncPage(integrationSyncPage - 1)">上一页</button><button class="secondary" :disabled="integrationSyncPage >= integrationSyncPageCount" @click="changeIntegrationSyncPage(integrationSyncPage + 1)">下一页</button></div></div>
            </section>
            <section class="card integration-policy-card">
              <div class="section-head">
                <div><span class="integration-section-label">通知策略</span><h2>通知策略</h2><p class="muted">统一查看业务提醒配置，修改时一次保存全部策略。</p></div>
                <div class="actions"><span class="tag" :class="integrationHealth.notification === 'app' ? 'success' : 'warning'">{{ notificationHealthLabel(integrationHealth.notification) }}</span><button class="secondary" type="button" :disabled="worklogReminderRunning" @click="runWorklogFillReminder">{{ worklogReminderRunning ? '发送中…' : '立即发送一次' }}</button><button class="secondary" type="button" @click="openIntegrationPolicyEditor">修改</button></div>
              </div>
              <div class="integration-policy-groups">
                <section v-for="group in integrationPolicyGroups" :key="group.key" class="integration-policy-group">
                  <div class="integration-policy-group-head"><div><strong>{{ group.label }}</strong><span>{{ group.description }}</span></div><small>{{ group.items.length }} 项</small></div>
                  <div class="integration-policy-list">
                    <div v-for="policy in group.items" :key="policy.notification_type" class="integration-policy-row">
                      <div class="integration-policy-toggle"><span class="integration-policy-status-dot" :class="policy.enabled ? 'enabled' : 'disabled'"></span><span><strong>{{ policy.label }}</strong><small>{{ notificationPolicyDescription(policy.notification_type) }}</small></span></div>
                      <div class="integration-policy-readonly-controls"><span class="tag" :class="policy.enabled ? 'success' : 'neutral'">{{ policy.enabled ? '已启用' : '已停用' }}</span><span class="integration-policy-channel">{{ policy.send_channel === 'mock' ? '仅记录' : notificationHealthLabel(policy.send_channel) }}</span><span v-if="policy.notification_type.startsWith('STAGE_')" class="integration-policy-remind">提前 {{ policy.remind_days_before }} 天</span><span v-if="policy.notification_type === WORKLOG_FILL_REMINDER" class="integration-policy-remind">工作日 {{ reminderTimeText(policy) }} · {{ reminderScopeText(policy) }}{{ policy.only_unfilled ? ' · 仅未填报' : '' }}</span></div>
                    </div>
                  </div>
                </section>
              </div>
              <p class="integration-boundary"><b>通知边界</b> 本地审批状态是唯一业务依据，飞书负责提醒和内置浏览器入口。</p>
            </section>
            <div v-if="integrationPolicyEditOpen" class="modal-backdrop" @click.self="closeIntegrationPolicyEditor">
              <section class="modal-card integration-policy-edit-modal" role="dialog" aria-modal="true" aria-labelledby="integration-policy-edit-title">
                <div class="modal-head"><div><div class="eyebrow">通知策略</div><h2 id="integration-policy-edit-title">修改通知策略</h2><p class="muted">所有策略将在点击“统一保存”后一次生效。</p></div><button class="modal-close" type="button" aria-label="关闭通知策略编辑" :disabled="integrationPolicyBatchSaving" @click="closeIntegrationPolicyEditor">×</button></div>
                <div class="integration-policy-edit-list">
                  <section v-for="group in integrationPolicyGroups" :key="`edit-${group.key}`" class="integration-policy-edit-group">
                    <div class="integration-policy-group-head"><div><strong>{{ group.label }}</strong><span>{{ group.description }}</span></div></div>
                    <div v-for="policy in integrationPolicyDraft.filter((item) => group.items.some((groupItem) => groupItem.notification_type === item.notification_type))" :key="policy.notification_type" class="integration-policy-edit-row">
                      <div><strong>{{ policy.label }}</strong><small>{{ notificationPolicyDescription(policy.notification_type) }}</small></div>
                      <div class="integration-policy-edit-controls"><label class="check-line"><input v-model="policy.enabled" type="checkbox" />启用</label><label>通道<select v-model="policy.send_channel"><option value="app">飞书应用</option><option value="webhook">群机器人</option><option value="mock">仅记录</option></select></label><label v-if="policy.notification_type.startsWith('STAGE_')">提前天数<input v-model.number="policy.remind_days_before" type="number" min="0" max="365" /></label></div>
                      <div v-if="policy.notification_type === WORKLOG_FILL_REMINDER" class="integration-policy-schedule">
                        <label class="integration-policy-schedule-time">提醒时间<input v-model="policy.schedule_time" type="text" placeholder="09:00, 17:30" /><small>每个工作日生效，多个时刻用逗号分隔</small></label>
                        <label>通知范围<select v-model="policy.target_scope"><option value="ALL">全部在职人员</option><option value="DEPARTMENT">指定部门</option><option value="USER">指定人员</option></select></label>
                        <label v-if="policy.target_scope === 'DEPARTMENT'" class="integration-policy-schedule-target">选择部门（含下级）<select v-model="policy.target_id_list" multiple size="5"><option v-for="item in departments" :key="item.id" :value="item.id">{{ item.name }}</option></select></label>
                        <label v-else-if="policy.target_scope === 'USER'" class="integration-policy-schedule-target">选择人员<select v-model="policy.target_id_list" multiple size="6"><option v-for="item in demoUsers" :key="item.id" :value="item.id">{{ item.name }} · {{ item.department_name }}</option></select></label>
                        <label class="check-line"><input v-model="policy.only_unfilled" type="checkbox" />只提醒当天未填报的人</label>
                      </div>
                    </div>
                  </section>
                </div>
                <div class="form-footer"><button class="secondary" type="button" :disabled="integrationPolicyBatchSaving" @click="closeIntegrationPolicyEditor">取消</button><button class="primary" type="button" :disabled="integrationPolicyBatchSaving" @click="saveIntegrationPolicies">{{ integrationPolicyBatchSaving ? '保存中…' : '统一保存' }}</button></div>
              </section>
            </div>
          </div>
            <section v-if="worklogReminderPolicy" class="card worklog-reminder-card">
              <div class="section-head worklog-reminder-head">
                <div>
                  <span class="integration-section-label">工时填报提醒</span>
                  <h2>工时填报提醒</h2>
              <p class="muted">每个国家法定工作日按设定时刻提醒成员填报工时，已填报的人自动跳过。</p>
                </div>
                <div class="worklog-reminder-head-actions">
                  <button
                    type="button"
                    class="reminder-switch"
                    :class="{ on: worklogReminderPolicy.enabled }"
                    :disabled="worklogReminderSaving || worklogReminderEditing"
                    :aria-pressed="worklogReminderPolicy.enabled"
                    @click="toggleWorklogReminderEnabled"
                  ><i></i><span>{{ worklogReminderPolicy.enabled ? '已启用' : '已停用' }}</span></button>
                  <button v-if="!worklogReminderEditing" class="primary" type="button" @click="startWorklogReminderEdit">配置提醒</button>
                </div>
              </div>
              <div class="worklog-reminder-body">
                <div class="reminder-block">
                  <div class="reminder-block-head"><strong>提醒时刻</strong><span>按国家法定工作日生效，调休上班日会提醒，法定假日不提醒</span></div>
                  <div class="reminder-time-chips">
                    <span v-for="(slot, index) in activeReminderTimes" :key="slot" class="reminder-time-chip">{{ slot }}<button v-if="worklogReminderEditing" type="button" :aria-label="`删除 ${slot}`" @click="removeReminderTime(index)">×</button></span>
                    <span v-if="!activeReminderTimes.length" class="reminder-placeholder">尚未设置提醒时刻</span>
                  </div>
                  <div v-if="worklogReminderEditing" class="reminder-time-editor">
                    <input v-model="reminderTimeInput" type="time" aria-label="提醒时刻" />
                    <button class="secondary" type="button" @click="addReminderTime(reminderTimeInput)">添加时刻</button>
                    <span class="reminder-quick">常用时刻：<button v-for="slot in ['09:00', '12:00', '17:30']" :key="slot" type="button" class="reminder-quick-button" @click="addReminderTime(slot)">{{ slot }}</button></span>
                  </div>
                </div>
                <div class="reminder-block">
                  <div class="reminder-block-head"><strong>发送条件</strong></div>
                  <label class="reminder-check"><input v-model="worklogReminderDraft.only_unfilled" type="checkbox" :disabled="!worklogReminderEditing" /><span>只提醒当天还没有填报的人</span></label>
                  <label class="reminder-check"><span class="reminder-check-label">通知通道</span><select v-model="worklogReminderDraft.send_channel" :disabled="!worklogReminderEditing"><option value="app">飞书应用</option><option value="webhook">群机器人</option><option value="mock">仅记录不发送</option></select></label>
                </div>
                <div class="reminder-block reminder-block--scope">
                  <div class="reminder-block-head"><strong>通知范围</strong><span>{{ reminderTargetText }}</span></div>
                  <div class="reminder-scope">
                    <button
                      v-for="option in [{ value: 'ALL', label: '全部在职人员' }, { value: 'DEPARTMENT', label: '指定部门（含下级）' }, { value: 'USER', label: '指定人员' }]"
                      :key="option.value"
                      type="button"
                      class="reminder-scope-option"
                      :class="{ active: activeReminderScope === option.value }"
                      :disabled="!worklogReminderEditing"
                      @click="worklogReminderDraft.target_scope = option.value as 'ALL' | 'DEPARTMENT' | 'USER'"
                    >{{ option.label }}</button>
                  </div>
                  <template v-if="activeReminderScope === 'DEPARTMENT'">
                    <div class="reminder-picker">
                      <label v-for="item in departments" :key="item.id" class="reminder-pick" :class="{ selected: activeReminderIds.includes(item.id) }"><input type="checkbox" :checked="activeReminderIds.includes(item.id)" :disabled="!worklogReminderEditing" @change="toggleReminderTarget(item.id)" /><span>{{ item.name }}</span></label>
                      <span v-if="!departments.length" class="reminder-placeholder">暂无部门数据，请先同步组织架构</span>
                    </div>
                  </template>
                  <template v-else-if="activeReminderScope === 'USER'">
                    <label v-if="worklogReminderEditing" class="reminder-search"><span>搜索人员</span><input v-model.trim="reminderUserKeyword" placeholder="输入姓名或部门" /></label>
                    <div class="reminder-picker">
                      <label v-for="item in (worklogReminderEditing ? filteredReminderUsers : demoUsers.filter((user) => activeReminderIds.includes(user.id)))" :key="item.id" class="reminder-pick" :class="{ selected: activeReminderIds.includes(item.id) }"><input type="checkbox" :checked="activeReminderIds.includes(item.id)" :disabled="!worklogReminderEditing" @change="toggleReminderTarget(item.id)" /><span>{{ item.name }}<small>{{ item.department_name || '未同步部门' }}</small></span></label>
                      <span v-if="!filteredReminderUsers.length" class="reminder-placeholder">没有匹配的人员</span>
                    </div>
                  </template>
                </div>
              </div>
              <footer class="worklog-reminder-foot">
                <div class="reminder-foot-info">
                  <span :class="{ 'reminder-warn': !activeReminderTimes.length }">{{ nextReminderText }}</span>
                  <span class="reminder-foot-sep">·</span>
                  <span>{{ reminderTargetText }}</span>
                </div>
                <div class="actions">
                  <template v-if="worklogReminderEditing">
                    <button class="secondary" type="button" :disabled="worklogReminderSaving" @click="cancelWorklogReminderEdit">取消</button>
                    <button class="primary" type="button" :disabled="worklogReminderSaving" @click="saveWorklogReminder">{{ worklogReminderSaving ? '保存中…' : '保存设置' }}</button>
                  </template>
                  <button v-else class="secondary" type="button" :disabled="worklogReminderRunning || !worklogReminderPolicy.enabled" @click="runWorklogFillReminder">{{ worklogReminderRunning ? '发送中…' : '立即发送一次' }}</button>
                </div>
              </footer>
            </section>
            <section v-if="t1Reminder.policy" class="card worklog-reminder-card">
              <div class="section-head worklog-reminder-head">
                <div>
                  <span class="integration-section-label">工时补填提醒</span>
                  <h2>工时补填提醒（T-1）</h2>
                  <p class="muted">每个国家法定工作日按设定时刻检查上一个国家工作日漏填的工时，提醒成员当天补填。</p>
                </div>
                <div class="worklog-reminder-head-actions">
                  <button
                    type="button"
                    class="reminder-switch"
                    :class="{ on: t1Reminder.policy.enabled }"
                    :disabled="t1Reminder.saving || t1Reminder.editing"
                    :aria-pressed="t1Reminder.policy.enabled"
                    @click="t1Reminder.toggleEnabled"
                  ><i></i><span>{{ t1Reminder.policy.enabled ? '已启用' : '已停用' }}</span></button>
                  <button v-if="!t1Reminder.editing" class="primary" type="button" @click="t1Reminder.startEdit">配置提醒</button>
                </div>
              </div>
              <div class="worklog-reminder-body">
                <div class="reminder-block">
                  <div class="reminder-block-head"><strong>提醒时刻</strong><span>按国家法定工作日生效，检查的是上一个国家工作日</span></div>
                  <div class="reminder-time-chips">
                    <span v-for="(slot, index) in t1Reminder.activeTimes" :key="slot" class="reminder-time-chip">{{ slot }}<button v-if="t1Reminder.editing" type="button" :aria-label="`删除 ${slot}`" @click="t1Reminder.removeTime(index)">×</button></span>
                    <span v-if="!t1Reminder.activeTimes.length" class="reminder-placeholder">尚未设置提醒时刻</span>
                  </div>
                  <div v-if="t1Reminder.editing" class="reminder-time-editor">
                    <input v-model="t1Reminder.timeInput" type="time" aria-label="提醒时刻" />
                    <button class="secondary" type="button" @click="t1Reminder.addTime(t1Reminder.timeInput)">添加时刻</button>
                    <span class="reminder-quick">常用时刻：<button v-for="slot in ['08:30', '09:00', '09:30']" :key="slot" type="button" class="reminder-quick-button" @click="t1Reminder.addTime(slot)">{{ slot }}</button></span>
                  </div>
                </div>
                <div class="reminder-block">
                  <div class="reminder-block-head"><strong>发送条件</strong></div>
                  <label class="reminder-check"><input v-model="t1Reminder.draft.only_unfilled" type="checkbox" :disabled="!t1Reminder.editing" /><span>只提醒上一个工作日还没有填报的人</span></label>
                  <label class="reminder-check"><span class="reminder-check-label">通知通道</span><select v-model="t1Reminder.draft.send_channel" :disabled="!t1Reminder.editing"><option value="app">飞书应用</option><option value="webhook">群机器人</option><option value="mock">仅记录不发送</option></select></label>
                </div>
                <div class="reminder-block reminder-block--scope">
                  <div class="reminder-block-head"><strong>通知范围</strong><span>{{ t1Reminder.targetText }}</span></div>
                  <div class="reminder-scope">
                    <button
                      v-for="option in [{ value: 'ALL', label: '全部在职人员' }, { value: 'DEPARTMENT', label: '指定部门（含下级）' }, { value: 'USER', label: '指定人员' }]"
                      :key="option.value"
                      type="button"
                      class="reminder-scope-option"
                      :class="{ active: t1Reminder.activeScope === option.value }"
                      :disabled="!t1Reminder.editing"
                      @click="t1Reminder.draft.target_scope = option.value as 'ALL' | 'DEPARTMENT' | 'USER'"
                    >{{ option.label }}</button>
                  </div>
                  <template v-if="t1Reminder.activeScope === 'DEPARTMENT'">
                    <div class="reminder-picker">
                      <label v-for="item in departments" :key="item.id" class="reminder-pick" :class="{ selected: t1Reminder.activeIds.includes(item.id) }"><input type="checkbox" :checked="t1Reminder.activeIds.includes(item.id)" :disabled="!t1Reminder.editing" @change="t1Reminder.toggleTarget(item.id)" /><span>{{ item.name }}</span></label>
                      <span v-if="!departments.length" class="reminder-placeholder">暂无部门数据，请先同步组织架构</span>
                    </div>
                  </template>
                  <template v-else-if="t1Reminder.activeScope === 'USER'">
                    <label v-if="t1Reminder.editing" class="reminder-search"><span>搜索人员</span><input v-model.trim="t1Reminder.userKeyword" placeholder="输入姓名或部门" /></label>
                    <div class="reminder-picker">
                      <label v-for="item in (t1Reminder.editing ? t1Reminder.filteredUsers : demoUsers.filter((user) => t1Reminder.activeIds.includes(user.id)))" :key="item.id" class="reminder-pick" :class="{ selected: t1Reminder.activeIds.includes(item.id) }"><input type="checkbox" :checked="t1Reminder.activeIds.includes(item.id)" :disabled="!t1Reminder.editing" @change="t1Reminder.toggleTarget(item.id)" /><span>{{ item.name }}<small>{{ item.department_name || '未同步部门' }}</small></span></label>
                      <span v-if="!t1Reminder.filteredUsers.length" class="reminder-placeholder">没有匹配的人员</span>
                    </div>
                  </template>
                </div>
              </div>
              <footer class="worklog-reminder-foot">
                <div class="reminder-foot-info">
                  <span :class="{ 'reminder-warn': !t1Reminder.activeTimes.length }">{{ t1Reminder.nextText }}</span>
                  <span class="reminder-foot-sep">·</span>
                  <span>{{ t1Reminder.targetText }}</span>
                </div>
                <div class="actions">
                  <template v-if="t1Reminder.editing">
                    <button class="secondary" type="button" :disabled="t1Reminder.saving" @click="t1Reminder.cancelEdit">取消</button>
                    <button class="primary" type="button" :disabled="t1Reminder.saving" @click="t1Reminder.save">{{ t1Reminder.saving ? '保存中…' : '保存设置' }}</button>
                  </template>
                  <button v-else class="secondary" type="button" :disabled="t1Reminder.running || !t1Reminder.policy.enabled" @click="t1Reminder.run">{{ t1Reminder.running ? '发送中…' : '立即发送一次' }}</button>
                </div>
              </footer>
            </section>
          </template>
          <template v-else>
          <section class="card integration-notification-card">
            <div class="section-head"><div><span class="integration-section-label">消息记录</span><h2>通知中心</h2><p class="muted">统一查看工时审批、合同阶段、预算和收付款通知。</p></div><span class="tag teal">共 {{ integrationOverview?.notification_total ?? 0 }} 条</span></div>
            <div class="integration-notification-summary"><div><span>记录总数</span><strong>{{ integrationOverview?.notification_total ?? 0 }}</strong></div><div><span>当前页</span><strong>{{ integrationNotificationRows.length }}</strong></div><div><span>待重试</span><strong :class="(integrationOverview?.summary.retry_count || 0) ? 'negative-number' : 'positive-number'">{{ integrationOverview?.summary.retry_count ?? 0 }}</strong></div></div>
             <div class="integration-filters"><label>通知类型<select v-model="integrationNotificationType"><option value="">全部类型</option><option v-for="type in integrationNotificationTypes" :key="type" :value="type">{{ integrationNotificationTypeLabel(type) }}</option></select></label><label>发送状态<select v-model="integrationNotificationStatus"><option value="">全部状态</option><option value="SENT">发送成功</option><option value="FAILED">发送失败</option><option value="PENDING">发送中</option><option value="SKIPPED">策略关闭</option></select></label><div class="integration-filter-actions"><button class="primary" @click="queryIntegrationNotifications">查询</button><button class="secondary" @click="integrationNotificationType = ''; integrationNotificationStatus = ''; queryIntegrationNotifications()">重置筛选</button></div></div>
            <div v-if="integrationOverviewLoading" class="empty">正在读取通知记录…</div>
            <div v-else-if="!integrationNotificationRows.length" class="empty">当前没有匹配的通知记录。</div>
            <div v-else class="table-wrap"><table class="integration-notification-table"><thead><tr><th>时间</th><th>通知类型</th><th>业务对象</th><th>接收人</th><th>通道</th><th>状态</th><th>操作</th></tr></thead><tbody><tr v-for="item in integrationNotificationRows" :key="`${item.record_kind}-${item.id}`"><td>{{ formatDateTime(item.created_at) }}</td><td><strong>{{ integrationNotificationTypeLabel(item.notification_type) }}</strong><small v-if="item.retry_count">已重试 {{ item.retry_count }} 次</small></td><td><button class="detail-link" @click="openIntegrationNotification(item)">{{ item.source_label }}</button></td><td>{{ item.recipient_name }}</td><td>{{ notificationHealthLabel(item.channel) }}</td><td><span class="tag" :class="integrationNotificationStatusClass(item.status)">{{ integrationNotificationStatusLabel(item.status) }}</span><small v-if="item.error_message" class="integration-error-text">{{ notificationErrorLabel(item.error_message) }}</small></td><td><div class="table-actions"><button class="text-button" @click="openIntegrationNotification(item)">详情</button><button v-if="item.status === 'FAILED'" class="text-button" @click.stop="retryIntegrationNotification(item)">重新发送</button></div></td></tr></tbody></table></div>
            <div v-if="integrationNotificationTotal" class="admin-pagination integration-notification-pagination"><span>第 {{ integrationNotificationPage }} / {{ integrationNotificationPageCount }} 页 · 共 {{ integrationNotificationTotal }} 条</span><div class="admin-pagination-actions"><button class="secondary" :disabled="integrationNotificationPage <= 1" @click="changeIntegrationNotificationPage(integrationNotificationPage - 1)">上一页</button><button class="secondary" :disabled="integrationNotificationPage >= integrationNotificationPageCount" @click="changeIntegrationNotificationPage(integrationNotificationPage + 1)">下一页</button></div></div>
          </section>
          </template>
        </section>
        <section
          v-else-if="page === 'configuration'"
          class="page-view configuration-page"
        >
          <div class="page-head">
            <div>
              <div class="eyebrow">系统管理 / 基础配置</div>
              <h1>基础配置</h1>
              <p class="muted">
                维护项目和工时表单中的下拉选项；选项值用于系统存储，显示名称可随时调整。
              </p>
            </div>
            <button v-if="canAction('configuration', 'CREATE')" class="primary" @click="openConfigurationForm">
              ＋ 新增选项
            </button>
          </div>
          <section class="card configuration-layout">
            <aside class="configuration-categories">
              <p class="configuration-categories-hint">平铺选项</p>
              <button
                v-for="category in flatConfigCategories"
                :key="category"
                :class="{ active: configurationCategory === category }"
                @click="configurationCategory = category"
              >
                <span>{{ configCategoryLabel(category) }}</span
                ><small
                  >{{ (adminConfigOptions[category] || []).length }} 项</small
                >
              </button>
            </aside>
            <section class="configuration-list">
              <div class="section-head">
                <div>
                  <h2>{{ configCategoryLabel(configurationCategory) }}</h2>
                  <p class="muted">
                    停用后不会出现在新增表单中，已使用的选项不能停用或删除。
                  </p>
                </div>
                <span class="tag teal"
                  >{{
                    visibleConfigOptions.filter((option) => option.is_active)
                      .length
                  }}
                  项启用</span
                >
              </div>
              <div v-if="configurationLoading" class="empty">
                正在读取配置项…
              </div>
              <div v-else-if="!visibleConfigOptions.length" class="empty">
                当前分类还没有配置项。
              </div>
              <div v-else class="configuration-options">
                <div
                  v-for="option in visibleConfigOptions"
                  :key="option.id"
                  class="configuration-option-row"
                  :class="{ inactive: !option.is_active }"
                >
                  <div>
                    <strong>{{ option.label }}</strong
                    ><small
                      >值：{{ option.value
                      }}<span v-if="option.is_builtin"> · 系统默认</span></small
                    >
                  </div>
                  <span class="configuration-order">{{
                    option.sort_order
                  }}</span
                  ><span
                    class="tag"
                    :class="option.is_active ? 'success' : 'neutral'"
                    >{{ option.is_active ? "启用" : "停用" }}</span
                  >
                  <div class="table-actions">
                    <button
                      v-if="canAction('configuration', 'EDIT')"
                      class="text-button"
                      @click="editConfigurationOption(option)"
                    >
                      编辑</button
                    ><button
                      v-if="canAction('configuration', 'DELETE')"
                      class="text-button danger-button"
                      :disabled="option.is_builtin"
                      @click="deleteConfigurationOption(option)"
                    >
                      删除
                    </button>
                  </div>
                </div>
              </div>
            </section>
          </section>
          <section class="card work-calendar-card">
            <div class="section-head">
              <div>
                <h2>工作日历</h2>
                <p class="muted">
                  维护法定假日和调休工作日；未配置日期默认按周一至周五为工作日、周六周日为非工作日。
                </p>
              </div>
              <div class="work-calendar-toolbar">
                <label
                  >年份<input
                    v-model.number="workCalendarYear"
                    type="number"
                    min="2000"
                    max="2100"
                    @change="refreshAdminConfiguration"
                /></label>
                <button class="secondary" @click="refreshAdminConfiguration">
                  查询
                </button>
                <button
                  v-if="canAction('configuration', 'CREATE')"
                  class="primary"
                  @click="openWorkCalendarForm()"
                >
                  ＋ 新增日期
                </button>
              </div>
            </div>
            <div class="work-calendar-summary">
              <span class="tag teal">覆盖 {{ adminWorkCalendarItems.length }} 天</span>
              <span class="tag success">调休工作日 {{ workCalendarStats.workday }} 天</span>
              <span class="tag neutral">法定假日 {{ workCalendarStats.holiday }} 天</span>
              <small>工时天数、填报提醒和 T-1 补填提醒均使用该日历。</small>
            </div>
            <div v-if="workCalendarLoading" class="empty">正在读取工作日历…</div>
            <div v-else-if="!sortedWorkCalendarItems.length" class="empty">
              当前年份暂无覆盖项，将完全按默认周末规则计算。
            </div>
            <div v-else class="table-wrap compact-table">
              <table>
                <thead>
                  <tr>
                    <th>日期</th>
                    <th>类型</th>
                    <th>名称</th>
                    <th>来源</th>
                    <th>属性</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in sortedWorkCalendarItems" :key="item.calendar_date">
                    <td><strong>{{ item.calendar_date }}</strong></td>
                    <td>
                      <span class="tag" :class="item.day_type === 'WORKDAY' ? 'success' : 'neutral'">
                        {{ workCalendarTypeLabel(item.day_type) }}
                      </span>
                    </td>
                    <td>{{ item.name }}</td>
                    <td>{{ item.source || '手工维护' }}</td>
                    <td>{{ item.is_builtin ? '内置官方' : '自定义' }}</td>
                    <td>
                      <div class="table-actions">
                        <button
                          v-if="canAction('configuration', 'EDIT')"
                          class="text-button"
                          @click="openWorkCalendarForm(item)"
                        >
                          编辑
                        </button>
                        <button
                          v-if="canAction('configuration', 'DELETE') && !item.is_builtin"
                          class="text-button danger-button"
                          @click="deleteWorkCalendarDay(item)"
                        >
                          删除
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
          <section class="card classification-tree-card">
            <div class="section-head">
              <div>
                <h2>分类体系</h2>
                <p class="muted">
                  项目分类按两级树维护：先建项目大类，再在大类下挂项目小类；项目表单按此口径联动。成本归集统一使用 8 项预算项，不再单独维护成本分类。
                </p>
              </div>
              <div class="classification-tree-tabs">
                <button
                  v-for="tree in classificationTreeKeys"
                  :key="tree"
                  type="button"
                  :class="{ active: classificationTreeKey === tree }"
                  @click="classificationTreeKey = tree"
                >
                  {{ classificationTreeLabel(tree) }}
                </button>
              </div>
            </div>
            <div class="classification-tree-toolbar">
              <span class="tag teal"
                >{{ visibleClassificationTree.length }} 个大类</span
              >
              <button
                v-if="canAction('configuration', 'CREATE')"
                class="secondary"
                @click="openClassificationForm(classificationTreeKey, null)"
              >
                ＋ 新增{{
                  classificationTreeKey === "project_category"
                    ? "项目大类"
                    : "成本大类"
                }}
              </button>
            </div>
            <div v-if="classificationLoading" class="empty">
              正在读取分类树…
            </div>
            <div v-else-if="!visibleClassificationTree.length" class="empty">
              当前分类树还没有大类，请先新增。
            </div>
            <div v-else class="classification-tree">
              <div
                v-for="node in visibleClassificationTree"
                :key="node.id"
                class="classification-node"
                :class="{ inactive: !node.is_active }"
              >
                <div class="classification-node-head">
                  <div>
                    <strong>{{ node.label }}</strong>
                    <small
                      >值：{{ node.value
                      }}<span v-if="node.is_builtin"> · 系统默认</span></small
                    >
                  </div>
                  <span class="tag"
                    >{{ node.children.length }} 个{{
                      classificationChildLabel(classificationTreeKey)
                    }}</span
                  >
                  <span
                    class="tag"
                    :class="node.is_active ? 'success' : 'neutral'"
                    >{{ node.is_active ? "启用" : "停用" }}</span
                  >
                  <div class="table-actions">
                    <button
                      v-if="canAction('configuration', 'CREATE')"
                      class="text-button"
                      @click="
                        openClassificationForm(classificationTreeKey, node)
                      "
                    >
                      加小类</button
                    ><button
                      v-if="canAction('configuration', 'EDIT')"
                      class="text-button"
                      @click="editClassificationNode(classificationTreeKey, node)"
                    >
                      编辑</button
                    ><button
                      v-if="canAction('configuration', 'EDIT')"
                      class="text-button"
                      @click="toggleClassificationNode(node)"
                    >
                      {{ node.is_active ? "停用" : "启用" }}</button
                    ><button
                      v-if="canAction('configuration', 'DELETE')"
                      class="text-button danger-button"
                      @click="deleteClassificationNode(node)"
                    >
                      删除
                    </button>
                  </div>
                </div>
                <div
                  v-if="!node.children.length"
                  class="classification-children-empty"
                >
                  暂无{{ classificationChildLabel(classificationTreeKey) }}
                </div>
                <div v-else class="classification-children">
                  <div
                    v-for="child in node.children"
                    :key="child.id"
                    class="classification-child"
                    :class="{ inactive: !child.is_active }"
                  >
                    <span class="classification-child-name">{{
                      child.label
                    }}</span>
                    <small>{{ child.value }}</small>
                    <span
                      class="tag"
                      :class="child.is_active ? 'success' : 'neutral'"
                      >{{ child.is_active ? "启用" : "停用" }}</span
                    >
                    <div class="table-actions">
                      <button
                        v-if="canAction('configuration', 'EDIT')"
                        class="text-button"
                        @click="editClassificationNode(classificationTreeKey, child)"
                      >
                        编辑</button
                      ><button
                        v-if="canAction('configuration', 'EDIT')"
                        class="text-button"
                        @click="toggleClassificationNode(child)"
                      >
                        {{ child.is_active ? "停用" : "启用" }}</button
                      ><button
                        v-if="canAction('configuration', 'DELETE')"
                        class="text-button danger-button"
                        @click="deleteClassificationNode(child)"
                      >
                        删除
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </section>
          <section class="card org-approval-config-card">
            <div class="section-head">
              <div>
                <h2>组织审批配置</h2>
                <p class="muted">
                  非项目工时按部门负责人审批；审批人是本人时，自动转直属上级。
                </p>
              </div>
              <span class="tag teal">工时审批规则</span>
            </div>
            <div v-if="orgApprovalLoading" class="empty">
              正在读取组织审批配置…
            </div>
            <div v-else class="org-approval-grid">
              <div class="org-approval-market">
                <div>
                  <strong>市场部门</strong>
                  <small>观摩推广工时、市场营销工时会由该部门负责人审批</small>
                </div>
                <select v-model.number="orgApprovalConfig.market_department_id">
                  <option :value="0">未设置</option>
                  <option
                    v-for="department in orgApprovalConfig.departments"
                    :key="department.id"
                    :value="department.id"
                  >
                    {{ department.path }}
                  </option>
                </select>
                <button v-if="canAction('configuration', 'EDIT')" class="secondary" @click="saveMarketDepartment">
                  保存市场部门
                </button>
              </div>
              <div class="org-approval-pane">
                <div class="mini-filter-bar">
                  <strong>部门负责人</strong>
                  <input
                    v-model.trim="orgApprovalDepartmentKeyword"
                    type="search"
                    placeholder="筛选部门/负责人"
                  />
                </div>
                <div class="table-wrap compact-table">
                  <table>
                    <thead>
                      <tr>
                        <th>部门</th>
                        <th>负责人</th>
                        <th>操作</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr
                        v-for="item in filteredOrgApprovalDepartments"
                        :key="item.id"
                      >
                        <td>
                          <strong>{{ item.name }}</strong>
                          <small>{{ item.path }}</small>
                        </td>
                        <td>
                          <select v-model.number="item.manager_user_id">
                            <option :value="null">未设置</option>
                            <option
                              v-for="person in orgApprovalPersonOptions"
                              :key="person.id"
                              :value="person.id"
                            >
                              {{ person.name }} · {{ person.department_name || "未分配部门" }}
                            </option>
                          </select>
                        </td>
                        <td>
                          <button
                            v-if="canAction('configuration', 'EDIT')"
                            class="text-button"
                            @click="saveDepartmentManager(item)"
                          >
                            保存
                          </button>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
              <div class="org-approval-pane">
                <div class="mini-filter-bar">
                  <strong>人员直属上级</strong>
                  <input
                    v-model.trim="orgApprovalUserKeyword"
                    type="search"
                    placeholder="筛选人员/部门/上级"
                  />
                </div>
                <div class="table-wrap compact-table">
                  <table>
                    <thead>
                      <tr>
                        <th>人员</th>
                        <th>直属上级</th>
                        <th>操作</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="item in filteredOrgApprovalUsers" :key="item.id">
                        <td>
                          <strong>{{ item.name }}</strong>
                          <small>{{ item.department_path }}</small>
                        </td>
                        <td>
                          <select v-model.number="item.supervisor_user_id">
                            <option :value="null">未设置</option>
                            <option
                              v-for="person in orgApprovalPersonOptions.filter((person) => person.id !== item.id)"
                              :key="person.id"
                              :value="person.id"
                            >
                              {{ person.name }} · {{ person.department_name || "未分配部门" }}
                            </option>
                          </select>
                          <small v-if="item.supervisor_name" class="muted">飞书同步：{{ item.supervisor_name }}</small>
                        </td>
                        <td>
                          <button
                            v-if="canAction('configuration', 'EDIT')"
                            class="text-button"
                            @click="saveUserSupervisor(item)"
                          >
                            保存
                          </button>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </section>
          <div v-if="configurationFormOpen" class="modal-backdrop">
            <section
              class="modal-card configuration-modal"
              role="dialog"
              aria-modal="true"
              aria-labelledby="configuration-modal-title"
            >
              <div class="modal-head">
                <div>
                  <div class="eyebrow">配置选项</div>
                  <h2 id="configuration-modal-title">
                    {{ configurationEditingId ? "编辑配置项" : "新增配置项" }}
                  </h2>
                  <p class="muted">新增项请使用唯一值；系统默认项不能删除。</p>
                </div>
                <button
                  class="modal-close"
                  aria-label="关闭弹窗"
                  @click="resetConfigurationForm"
                >
                  ×
                </button>
              </div>
              <div class="form-grid">
                <label
                  >配置分类<select
                    v-model="configurationForm.category"
                    :disabled="Boolean(configurationEditingId)"
                  >
                    <option
                      v-for="category in flatConfigCategories"
                      :key="category"
                      :value="category"
                    >
                      {{ configCategoryLabel(category) }}
                    </option>
                  </select></label
                ><label
                  >存储值<input
                    v-model.trim="configurationForm.value"
                    :disabled="Boolean(configurationEditingId)"
                    placeholder="例如：客户项目" /></label
                ><label
                  >显示名称<input
                    v-model.trim="configurationForm.label"
                    placeholder="如 客户项目" /></label
                ><label
                  >排序<input
                    v-model.number="configurationForm.sort_order"
                    type="number"
                    min="0"
                    step="1" /></label
                ><label class="configuration-active-field"
                  ><input
                    v-model="configurationForm.is_active"
                    type="checkbox"
                  />启用此选项</label
                >
              </div>
              <div class="form-footer">
                <button class="secondary" @click="resetConfigurationForm">
                  取消</button
                ><button class="primary" @click="saveConfigurationOption">
                  保存配置项
                </button>
              </div>
            </section>
          </div>
          <div v-if="workCalendarFormOpen" class="modal-backdrop">
            <section
              class="modal-card configuration-modal"
              role="dialog"
              aria-modal="true"
              aria-labelledby="work-calendar-modal-title"
            >
              <div class="modal-head">
                <div>
                  <div class="eyebrow">基础配置 / 工作日历</div>
                  <h2 id="work-calendar-modal-title">维护工作日历</h2>
                  <p class="muted">
                    调休工作日会计入工时并触发提醒；法定假日不计入工时且不提醒。
                  </p>
                </div>
                <button
                  class="modal-close"
                  aria-label="关闭弹窗"
                  @click="workCalendarFormOpen = false"
                >
                  ×
                </button>
              </div>
              <div class="form-grid">
                <label
                  >日期<input
                    v-model="workCalendarForm.calendar_date"
                    type="date" /></label
                ><label
                  >类型<select v-model="workCalendarForm.day_type">
                    <option value="WORKDAY">调休工作日</option>
                    <option value="HOLIDAY">法定假日</option>
                  </select></label
                ><label
                  >名称<input
                    v-model.trim="workCalendarForm.name"
                    placeholder="如 春节 / 国庆调休上班" /></label
                ><label
                  >来源/备注<input
                    v-model.trim="workCalendarForm.source"
                    placeholder="如 国务院办公厅通知 / 公司临时调整" /></label
                >
              </div>
              <div class="form-footer">
                <button class="secondary" @click="workCalendarFormOpen = false">
                  取消</button
                ><button class="primary" @click="saveWorkCalendarDay">
                  保存工作日历
                </button>
              </div>
            </section>
          </div>
          <div v-if="classificationFormOpen" class="modal-backdrop">
            <section
              class="modal-card configuration-modal"
              role="dialog"
              aria-modal="true"
              aria-labelledby="classification-modal-title"
            >
              <div class="modal-head">
                <div>
                  <div class="eyebrow">分类节点</div>
                  <h2 id="classification-modal-title">
                    {{
                      classificationEditingId
                        ? "编辑分类项"
                        : classificationForm.parent_id
                          ? "新增子分类"
                          : "新增大类"
                    }}
                  </h2>
                  <p class="muted">
                    编码用于系统存储且创建后不可修改；显示名称可随时调整。停用后不再出现在新增表单中。
                  </p>
                </div>
                <button
                  class="modal-close"
                  aria-label="关闭弹窗"
                  @click="classificationFormOpen = false"
                >
                  ×
                </button>
              </div>
              <div class="form-grid">
                <label
                  >所属分类树<input
                    :value="classificationTreeLabel(classificationForm.tree)"
                    disabled
                /></label>
                <label
                  >上级大类<input
                    :value="
                      classificationForm.parent_id
                        ? (classificationNodes.find(
                            (item) => item.id === classificationForm.parent_id,
                          )?.label ?? '—')
                        : '（顶层大类）'
                    "
                    disabled
                /></label>
                <label
                  >分类编码<input
                    v-model.trim="classificationForm.value"
                    :disabled="Boolean(classificationEditingId)"
                    placeholder="例如：经营项目" /></label
                ><label
                  >显示名称<input
                    v-model.trim="classificationForm.label"
                    placeholder="如 经营项目" /></label
                ><label
                  >排序<input
                    v-model.number="classificationForm.sort_order"
                    type="number"
                    min="0"
                    step="1" /></label
                ><label class="configuration-active-field"
                  ><input
                    v-model="classificationForm.is_active"
                    type="checkbox"
                  />启用此分类</label
                >
              </div>
              <div class="form-footer">
                <button
                  class="secondary"
                  @click="classificationFormOpen = false"
                >
                  取消</button
                ><button class="primary" @click="saveClassificationNode">
                  保存分类项
                </button>
              </div>
            </section>
          </div>
        </section>
        <section
          v-else-if="page === 'monthlyWorklogLedger'"
          class="page-view admin-worklogs-page"
        >
          <div class="page-head">
            <div>
              <div class="eyebrow">工时管理 / 月度台账</div>
              <h1>工时月度台账</h1>
              <p class="muted">
                默认汇总本月每个项目的工时，可导出汇总，也可以点击项目查看当月明细。
              </p>
            </div>
            <div class="actions">
              <button class="primary" @click="queryMonthlyLedger">查询</button>
              <button
                v-if="canAction('worklogs', 'EXPORT')"
                class="secondary"
                @click="exportMonthlyLedgerSummary"
              >
                导出汇总
              </button>
            </div>
          </div>
          <section class="card admin-worklog-filter-card">
            <div class="admin-worklog-filters">
              <label>月份<input v-model="monthlyLedgerMonth" type="month" /></label>
              <label class="admin-project-field">项目<input v-model.trim="monthlyLedgerProjectKeyword" placeholder="项目名称或编号" /></label>
              <label>项目类型<select v-model="monthlyLedgerProjectType"><option value="">全部类型</option><option v-for="option in projectCategoryOptions" :key="option.value" :value="option.value">{{ option.label }}</option></select></label>
              <label>项目状态<select v-model="monthlyLedgerProjectStatus"><option value="">全部状态</option><option v-for="option in activeConfigOptions('project_status')" :key="option.value" :value="option.value">{{ option.label }}</option></select></label>
              <label>所属部门<select v-model="monthlyLedgerDepartment"><option value="">全部部门</option><option v-for="name in monthlyLedgerDepartmentOptions" :key="name" :value="name">{{ name }}</option></select></label>
              <label>项目负责人<select v-model.number="monthlyLedgerOwnerId"><option :value="0">全部负责人</option><option v-for="person in demoUsers" :key="person.id" :value="person.id">{{ person.name }} · {{ person.department_name }}</option></select></label>
            </div>
            <div class="admin-summary-strip">
              <span>{{ monthlyLedgerMonth || '本月' }}</span>
              <span>项目 {{ monthlyLedgerSummary.total_projects || 0 }} 个</span>
              <span>合计 {{ monthlyLedgerSummary.total_days || 0 }} 天</span>
              <span>已通过 {{ monthlyLedgerSummary.approved_days || 0 }} 天</span>
              <span>审批中 {{ monthlyLedgerSummary.pending_days || 0 }} 天</span>
              <span>已驳回 {{ monthlyLedgerSummary.rejected_days || 0 }} 天</span>
            </div>
          </section>
          <section class="card admin-worklog-list-card">
            <div class="section-head">
              <div>
                <h2>项目月度工时汇总</h2>
                <p class="muted">按项目汇总月度工时；点击项目名称查看该月明细。</p>
              </div>
              <span class="tag teal">总计 {{ monthlyLedgerSummary.total_days || 0 }} 天</span>
            </div>
            <div v-if="monthlyLedgerLoading" class="empty">正在查询月度台账…</div>
            <div v-else-if="!monthlyLedgerItems.length" class="empty">
              <h2>暂无项目工时</h2>
              <p>当前月份或筛选条件下没有项目类工时。</p>
            </div>
            <div v-else class="table-wrap">
              <table class="admin-worklog-table">
                <thead>
                  <tr>
                    <th>项目</th>
                    <th>类型 / 状态</th>
                    <th>所属部门</th>
                    <th>负责人</th>
                    <th>填报人数</th>
                    <th>已通过</th>
                    <th>审批中</th>
                    <th>已驳回</th>
                    <th>合计</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in monthlyLedgerItems" :key="item.project_id">
                    <td class="admin-worklog-summary">
                      <button class="detail-link" @click="openMonthlyLedgerDetails(item)">{{ item.project_name }}</button>
                      <span>{{ item.project_code }}</span>
                    </td>
                    <td><strong>{{ item.project_type_name }}</strong><small>{{ item.project_status_name }}</small></td>
                    <td>{{ item.department_name }}</td>
                    <td>{{ item.owner_name || '未配置' }}</td>
                    <td>{{ item.user_count }} 人</td>
                    <td class="admin-worklog-quantity"><strong>{{ item.approved_days }}</strong><small>天</small></td>
                    <td class="admin-worklog-quantity"><strong>{{ item.pending_days }}</strong><small>天</small></td>
                    <td class="admin-worklog-quantity"><strong>{{ item.rejected_days }}</strong><small>天</small></td>
                    <td class="admin-worklog-quantity"><strong>{{ item.total_days }}</strong><small>天</small></td>
                    <td>
                      <div class="table-actions">
                        <button class="text-button" @click="openMonthlyLedgerDetails(item)">查看明细</button>
                        <button class="text-button" @click="openMonthlyLedgerPrint(item)">打印</button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
          <section v-if="monthlyLedgerDetails || monthlyLedgerDetailLoading" class="card admin-worklog-list-card">
            <div class="section-head">
              <div>
                <h2>{{ monthlyLedgerDetails?.project_name || '项目工时明细' }}</h2>
                <p class="muted">{{ monthlyLedgerDetails?.month || monthlyLedgerMonth }} 月工时明细 · 共 {{ monthlyLedgerDetails?.items.length || 0 }} 条</p>
              </div>
              <div class="actions">
                <button class="secondary" @click="monthlyLedgerDetails = null">返回汇总</button>
                <button v-if="monthlyLedgerDetails && canAction('worklogs', 'EXPORT')" class="secondary" @click="exportMonthlyLedgerDetails">导出明细</button>
              </div>
            </div>
            <div v-if="monthlyLedgerDetailLoading" class="empty">正在加载项目工时明细…</div>
            <div v-else-if="monthlyLedgerDetails && !monthlyLedgerDetails.items.length" class="empty">该项目本月暂无工时明细。</div>
            <div v-else-if="monthlyLedgerDetails" class="table-wrap">
              <table class="admin-worklog-table">
                <thead>
                  <tr>
                    <th>填报 / 工时日期</th>
                    <th>人员 / 部门</th>
                    <th>工作内容</th>
                    <th>阶段</th>
                    <th>工时</th>
                    <th>审批人</th>
                    <th>状态</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in monthlyLedgerDetails.items" :key="item.id">
                    <td class="admin-worklog-date"><strong>{{ item.fill_date || item.start_date }}</strong><small>{{ item.start_date }}<small v-if="item.end_date !== item.start_date"> 至 {{ item.end_date }}</small></small></td>
                    <td><strong>{{ item.user_name_snapshot }}</strong><small>{{ item.user_department_name }}</small></td>
                    <td class="admin-worklog-summary"><strong>{{ workTypeLabel(item.work_type) }}</strong><span>{{ item.description }}</span></td>
                    <td>{{ item.stage }}<small>{{ workStatusLabel(item.work_status) }}</small></td>
                    <td class="admin-worklog-quantity"><strong>{{ item.quantity }}</strong><small>天</small></td>
                    <td>{{ item.approver_name_snapshot || '未配置' }}</td>
                    <td><span class="tag" :class="statusClass(item.status)">{{ statusLabel(item.status) }}</span><small v-if="item.serial_no">{{ item.serial_no }}</small></td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
          <div v-if="monthlyLedgerPrintOpen" class="modal-backdrop monthly-print-backdrop">
            <section class="modal-card monthly-print-modal" role="dialog" aria-modal="true">
              <div class="modal-head monthly-print-toolbar">
                <div>
                  <span class="eyebrow">月度台账 / 打印预览</span>
                  <h2>项目月度工时汇总表</h2>
                </div>
                <div class="actions">
                  <button class="secondary" @click="closeMonthlyLedgerPrint">关闭</button>
                  <button class="primary" :disabled="monthlyLedgerPrintLoading || !monthlyLedgerPrintData" @click="printMonthlyLedger">打印</button>
                </div>
              </div>
              <div v-if="monthlyLedgerPrintLoading" class="empty">正在生成打印表…</div>
              <div v-else-if="monthlyLedgerPrintData" class="monthly-print-paper">
                <div class="monthly-print-title">
                  <h1>项目月度工时汇总表</h1>
                </div>
                <div class="monthly-print-info">
                  <div><span>项目名称</span><strong>{{ monthlyLedgerPrintData.project_name }}</strong></div>
                  <div><span>年月</span><strong>{{ monthLabelText(monthlyLedgerPrintData.month) }}</strong></div>
                  <div><span>项目负责人</span><strong>{{ monthlyLedgerPrintData.project_owner_name || '未配置' }}</strong></div>
                  <div><span>工时合计</span><strong>{{ worklogHoursText(monthlyLedgerPrintData.total_quantity) }}</strong></div>
                </div>
                <table class="monthly-print-table">
                  <thead>
                    <tr>
                      <th>序号</th>
                      <th>人员</th>
                      <th>工时合计</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="row in monthlyLedgerPrintData.rows" :key="row.user_id">
                      <td>{{ row.index }}</td>
                      <td>{{ row.user_name }}</td>
                      <td>{{ worklogHoursText(row.quantity) }}</td>
                    </tr>
                    <tr v-if="!monthlyLedgerPrintData.rows.length">
                      <td colspan="3">当前项目本月暂无工时记录。</td>
                    </tr>
                  </tbody>
                  <tfoot>
                    <tr>
                      <td colspan="2">合计</td>
                      <td>{{ worklogHoursText(monthlyLedgerPrintData.total_quantity) }}</td>
                    </tr>
                  </tfoot>
                </table>
                <div class="monthly-print-signatures">
                  <div><span>项目负责人</span><i aria-hidden="true"></i></div>
                  <div><span>考勤员</span><i aria-hidden="true"></i></div>
                </div>
              </div>
            </section>
          </div>
        </section>
        <section
          v-else-if="page === 'adminWorklogs'"
          class="page-view admin-worklogs-page"
        >
          <div class="page-head">
            <div>
              <div class="eyebrow">系统管理 / 工时台账</div>
              <h1>工时管理</h1>
              <p class="muted">
                查看和维护全体人员工时，修改不会重置原审批状态。
              </p>
            </div>
            <div class="actions">
              <button class="primary" @click="queryAdminWorklogs">查询</button>
              <button
                v-if="canAction('worklogs', 'EXPORT')"
                class="secondary"
                @click="exportAdminWorklogs"
              >
                导出明细
              </button>
            </div>
          </div>
          <section class="card admin-worklog-filter-card">
            <div class="admin-worklog-filters">
              <label
                >填报开始日期<input v-model="adminPeriodStart" type="date"
              /></label>
              <label
                >填报结束日期<input v-model="adminPeriodEnd" type="date"
              /></label>
              <label
                >部门<select v-model="adminDepartment">
                  <option value="">全部部门</option>
                  <option
                    v-for="name in adminDepartmentOptions"
                    :key="name"
                    :value="name"
                  >
                    {{ name }}
                  </option>
                </select></label
              >
              <label
                >填报人<select v-model.number="adminUserId">
                  <option :value="0">全部人员</option>
                  <option
                    v-for="person in demoUsers"
                    :key="person.id"
                    :value="person.id"
                  >
                    {{ person.name }} · {{ person.department_name }}
                  </option>
                </select></label
              >
              <label
                >状态<select v-model="adminStatus">
                  <option value="">全部状态</option>
                  <option value="APPROVED">已通过</option>
                  <option value="PENDING_APPROVAL">审批中</option>
                  <option value="DRAFT">草稿</option>
                  <option value="REJECTED">已驳回</option>
                  <option value="LOCKED">已锁定</option>
                </select></label
              >
              <label class="admin-project-field"
                >项目<select v-model.number="adminProjectId">
                  <option :value="0">全部项目</option>
                  <option
                    v-for="project in projects"
                    :key="project.id"
                    :value="project.id"
                  >
                    {{ project.name }} · {{ project.code }}
                  </option>
                </select></label
              >
              <label class="admin-page-size-field"
                >每页条数<select
                  v-model="adminPageSizeMode"
                  @change="changeAdminPageSizeMode"
                >
                  <option value="10">10 条</option>
                  <option value="20">20 条</option>
                  <option value="50">50 条</option>
                  <option value="custom">自定义</option></select
                ><input
                  v-if="adminPageSizeMode === 'custom'"
                  v-model.number="adminPageSize"
                  type="number"
                  min="1"
                  max="200"
                  placeholder="1-200"
                  @change="changeAdminCustomPageSize"
              /></label>
            </div>
            <div class="admin-summary-strip">
              <span>当前 {{ adminWorklogTotal }} 条</span
              ><span>合计 {{ adminSummary.quantity || 0 }} 天</span
              ><span>已通过 {{ adminSummary.approved_count || 0 }} 条</span
              ><span>待审批 {{ adminSummary.pending_count || 0 }} 条</span>
            </div>
          </section>
          <section class="card admin-worklog-list-card">
            <div class="section-head">
              <div>
                <h2>全部工时明细</h2>
                <p class="muted">按填报日期倒序排列，操作仅管理员可见。</p>
              </div>
              <span class="tag teal"
                >总计 {{ adminSummary.quantity || 0 }} 天</span
              >
            </div>
            <div v-if="adminLoading" class="empty">正在查询工时明细…</div>
            <div v-else-if="!adminWorklogs.length" class="empty">
              <h2>没有匹配的工时</h2>
              <p>请调整日期、部门或人员条件后重新查询。</p>
            </div>
            <div v-else class="table-wrap">
              <table class="admin-worklog-table">
                <thead>
                  <tr>
                    <th>填报 / 工时日期</th>
                    <th>人员 / 部门</th>
                    <th>项目与工作内容</th>
                    <th>阶段</th>
                    <th>工时</th>
                    <th>审批人</th>
                    <th>状态</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in adminWorklogs" :key="item.id">
                    <td class="admin-worklog-date">
                      <strong>{{ item.fill_date || item.start_date }}</strong>
                      <small>{{ item.start_date
                      }}<small v-if="item.end_date !== item.start_date"
                        > 至 {{ item.end_date }}</small
                      ></small>
                    </td>
                    <td>
                      <strong>{{ item.user_name_snapshot }}</strong
                      ><small>{{ item.user_department_name }}</small>
                    </td>
                    <td class="admin-worklog-summary">
                      <strong>{{ item.project_name_snapshot }}</strong
                      ><span>{{ item.description }}</span>
                    </td>
                    <td>
                      {{ item.stage
                      }}<small>{{ workTypeLabel(item.work_type) }}</small>
                    </td>
                    <td class="admin-worklog-quantity">
                      <strong>{{ item.quantity }}</strong
                      ><small>天</small>
                    </td>
                    <td>{{ item.approver_name_snapshot || "未配置" }}</td>
                    <td>
                      <span class="tag" :class="statusClass(item.status)">{{
                        statusLabel(item.status)
                      }}</span
                      ><small v-if="item.serial_no">{{ item.serial_no }}</small>
                    </td>
                    <td>
                      <div class="table-actions">
                        <button
                          v-if="canAction('worklogs', 'EDIT')"
                          class="text-button"
                          @click="openAdminWorklogEditor(item)"
                        >
                          编辑</button
                        ><button
                          v-if="canAction('worklogs', 'DELETE')"
                          class="text-button danger-button"
                          @click="deleteAdminWorklog(item)"
                        >
                          删除
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            <div class="admin-pagination">
              <span
                >第 {{ adminPage }} / {{ adminPageCount }} 页 · 共
                {{ adminWorklogTotal }} 条</span
              >
              <div class="admin-pagination-actions">
                <button
                  class="secondary"
                  :disabled="adminPage <= 1"
                  @click="changeAdminPage(adminPage - 1)"
                >
                  上一页</button
                ><button
                  class="secondary"
                  :disabled="adminPage >= adminPageCount"
                  @click="changeAdminPage(adminPage + 1)"
                >
                  下一页
                </button>
              </div>
            </div>
          </section>
          <div v-if="adminWorklogFormOpen" class="modal-backdrop">
            <section
              class="modal-card admin-worklog-modal"
              role="dialog"
              aria-modal="true"
              aria-labelledby="admin-worklog-modal-title"
            >
              <div class="modal-head">
                <div>
                  <div class="eyebrow">工时台账</div>
                  <h2 id="admin-worklog-modal-title">编辑工时</h2>
                  <p class="muted">
                    只修改工时内容，当前审批状态和审批记录保持不变。
                  </p>
                </div>
                <button
                  class="modal-close"
                  aria-label="关闭弹窗"
                  @click="resetAdminWorklogForm"
                >
                  ×
                </button>
              </div>
              <div class="form-grid">
                <label
                  >项目大类<select v-model="adminForm.project_type">
                    <option value="" disabled>请选择项目大类</option>
                    <option
                      v-for="option in projectCategoryOptions"
                      :key="option.value"
                      :value="option.value"
                    >
                      {{ option.label }}
                    </option>
                  </select></label
                ><label
                  >项目<select v-model.number="adminForm.project_id">
                    <option :value="0" disabled>请选择项目</option>
                    <option
                      v-for="project in adminFilteredProjects"
                      :key="project.id"
                      :value="project.id"
                    >
                      {{ project.code }} · {{ project.name }}
                    </option>
                  </select></label
                ><label
                  >项目阶段<select v-model="adminForm.stage">
                    <option value="" disabled>请选择项目阶段</option>
                    <option
                      v-for="option in activeConfigOptions('project_stage')"
                      :key="option.value"
                      :value="option.value"
                    >
                      {{ option.label }}
                    </option>
                  </select></label
                ><label
                  >工时类型<select v-model="adminForm.work_type">
                    <option value="" disabled>请选择工时类型</option>
                    <option
                      v-for="option in activeConfigOptions('work_type')"
                      :key="option.value"
                      :value="option.value"
                    >
                      {{ option.label }}
                    </option>
                  </select></label
                ><label
                  >工作状态<select v-model="adminForm.work_status">
                    <option value="" disabled>请选择工作状态</option>
                    <option
                      v-for="option in activeConfigOptions('work_status')"
                      :key="option.value"
                      :value="option.value"
                    >
                      {{ option.label }}
                    </option>
                  </select></label
                ><label
                  >填报日期<input
                    v-model="adminForm.fill_date"
                    type="date" /></label
                ><label
                  >开始日期<input
                    v-model="adminForm.start_date"
                    type="date" /></label
                ><label
                  >结束日期<input
                    v-model="adminForm.end_date"
                    type="date" /></label
                ><label
                  >工时天数<input
                    v-model.number="adminForm.quantity"
                    type="number"
                    min="1"
                    step="1"
                    readonly /><small class="form-helper">按开始日期和结束日期自动计算（仅周一至周五，含首尾日期）</small></label
                ><label class="full"
                  >工作描述<textarea
                    v-model="adminForm.description"
                    placeholder="请输入工作内容"
                  ></textarea>
                </label>
              </div>
              <div class="form-footer">
                <button class="secondary" @click="resetAdminWorklogForm">
                  取消</button
                ><button class="primary" @click="saveAdminWorklog">
                  保存修改
                </button>
              </div>
            </section>
          </div>
        </section>
      </div>
    </main>
    <div
      v-if="mobileManagementOpen"
      class="mobile-management-backdrop"
      @click="mobileManagementOpen = false"
    ></div>
    <section
      v-if="mobileManagementOpen"
      class="mobile-management-sheet"
      aria-label="管理菜单"
    >
      <div class="mobile-sheet-head">
        <strong>管理菜单</strong>
        <button
          class="modal-close"
          aria-label="关闭管理菜单"
          @click="mobileManagementOpen = false"
        >
          ×
        </button>
      </div>
      <div class="mobile-sheet-grid">
        <button
          v-for="item in mobileManagementItems"
          :key="item.page"
          class="mobile-sheet-item"
          :class="{ active: page === item.page }"
          @click="go(item.page)"
        >
          <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use :href="`/menu-icons.svg#${item.icon}`"></use></svg></span>{{ item.label }}
        </button>
      </div>
    </section>
    <div
      v-if="selectedIntegrationSync"
      class="modal-backdrop"
      @click.self="closeIntegrationSync"
    >
      <section class="modal-card integration-sync-detail-modal" role="dialog" aria-modal="true" aria-labelledby="integration-sync-detail-title">
        <div class="modal-head">
          <div>
            <div class="eyebrow">组织同步记录</div>
            <h2 id="integration-sync-detail-title">组织同步详情</h2>
            <p class="muted">{{ formatDateTime(selectedIntegrationSync.created_at) }}</p>
          </div>
          <button class="modal-close" aria-label="关闭同步详情" @click="closeIntegrationSync">×</button>
        </div>
        <div class="notification-detail-grid integration-sync-detail-grid">
          <div><small>同步来源</small><strong>{{ selectedIntegrationSync.mode === "app" ? "飞书组织架构" : selectedIntegrationSync.mode === "mock" ? "演示组织架构" : selectedIntegrationSync.mode }}</strong></div>
          <div><small>同步结果</small><span class="tag" :class="selectedIntegrationSync.status === 'FAILED' ? 'danger' : 'success'">{{ selectedIntegrationSync.status === "FAILED" ? "失败" : "完成" }}</span></div>
          <div><small>组织成员</small><strong>{{ selectedIntegrationSync.user_count }} 人</strong></div>
          <div><small>组织部门</small><strong>{{ selectedIntegrationSync.department_count }} 个</strong></div>
          <div><small>新增人员</small><strong>{{ selectedIntegrationSync.added_user_count }} 人</strong></div>
          <div><small>更新人员</small><strong>{{ selectedIntegrationSync.updated_user_count }} 人</strong></div>
          <div><small>新增部门</small><strong>{{ selectedIntegrationSync.added_department_count }} 个</strong></div>
          <div><small>更新部门</small><strong>{{ selectedIntegrationSync.updated_department_count }} 个</strong></div>
          <div><small>耗时</small><strong>{{ selectedIntegrationSync.duration_ms }} ms</strong></div>
          <div v-if="selectedIntegrationSync.error_message" class="full notification-detail-error"><small>失败原因</small><strong>{{ selectedIntegrationSync.error_message }}</strong></div>
        </div>
        <div class="form-footer"><button class="primary" @click="closeIntegrationSync">关闭</button></div>
      </section>
    </div>
    <div
      v-if="selectedIntegrationNotification"
      class="modal-backdrop"
      @click.self="closeIntegrationNotification"
    >
      <section class="modal-card notification-detail-modal" role="dialog" aria-modal="true" aria-labelledby="notification-detail-title">
        <div class="modal-head">
          <div>
            <div class="eyebrow">通知中心</div>
            <h2 id="notification-detail-title">{{ integrationNotificationTypeLabel(selectedIntegrationNotification.notification_type) }}</h2>
            <p class="muted">{{ formatDateTime(selectedIntegrationNotification.created_at) }}</p>
          </div>
          <button class="modal-close" aria-label="关闭通知详情" @click="closeIntegrationNotification">×</button>
        </div>
        <div class="notification-detail-grid">
          <div><small>业务对象</small><strong>{{ selectedIntegrationNotification.source_label }}</strong></div>
          <div><small>接收人</small><strong>{{ selectedIntegrationNotification.recipient_name }}</strong></div>
          <div><small>发送通道</small><strong>{{ notificationHealthLabel(selectedIntegrationNotification.channel) }}</strong></div>
          <div><small>当前状态</small><span class="tag" :class="integrationNotificationStatusClass(selectedIntegrationNotification.status)">{{ integrationNotificationStatusLabel(selectedIntegrationNotification.status) }}</span></div>
          <div><small>消息 ID</small><strong>{{ selectedIntegrationNotification.message_id || "未生成" }}</strong></div>
          <div><small>重试次数</small><strong>{{ selectedIntegrationNotification.retry_count }} 次</strong></div>
          <div v-if="selectedIntegrationNotification.sent_at"><small>发送时间</small><strong>{{ formatDateTime(selectedIntegrationNotification.sent_at) }}</strong></div>
          <div v-if="selectedIntegrationNotification.error_message" class="full notification-detail-error"><small>失败原因</small><strong>{{ notificationErrorLabel(selectedIntegrationNotification.error_message) }}</strong></div>
        </div>
        <div class="form-footer">
          <button class="secondary" @click="closeIntegrationNotification">关闭</button>
          <button v-if="selectedIntegrationNotification.source_id" class="secondary" @click="openIntegrationNotificationSource">打开业务详情</button>
          <button v-if="selectedIntegrationNotification.status === 'FAILED'" class="primary" @click="retryIntegrationNotification(selectedIntegrationNotification); closeIntegrationNotification()">重新发送</button>
        </div>
      </section>
    </div>
    <div
      v-if="selectedBoardAgingBucket"
      class="modal-backdrop"
      @click.self="closeBoardAgingBucket"
    >
      <section class="modal-card board-aging-detail-modal" role="dialog" aria-modal="true" aria-labelledby="board-aging-detail-title">
        <div class="modal-head">
          <div>
            <div class="eyebrow">账龄明细</div>
            <h2 id="board-aging-detail-title">{{ selectedBoardAgingBucket.title }} · {{ selectedBoardAgingBucket.bucket.name }}</h2>
            <p class="muted">合计 {{ moneyText(selectedBoardAgingBucket.bucket.amount) }}，点击项目阶段可进入项目详情</p>
          </div>
          <button class="modal-close" aria-label="关闭账龄明细" @click="closeBoardAgingBucket">×</button>
        </div>
        <div class="board-aging-detail-list">
          <button v-for="item in selectedBoardAgingBucket.bucket.items" :key="`${item.project_id}-${item.stage_id}`" class="board-aging-detail-row" @click="openBoardAgingItem(item)">
            <span><strong>{{ item.project_name }}</strong><small>{{ item.contract_name }} · {{ item.stage_name }}</small></span>
            <strong>{{ moneyText(item.amount) }}</strong>
          </button>
        </div>
        <div class="form-footer"><button class="primary" @click="closeBoardAgingBucket">关闭</button></div>
      </section>
    </div>
    <div
      v-if="attachmentPreviewOpen"
      class="modal-backdrop attachment-preview-backdrop"
      @click.self="closeAttachmentPreview"
    >
      <section
        class="modal-card attachment-preview-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="attachment-preview-title"
      >
        <div class="modal-head">
          <div class="attachment-preview-title">
            <div class="eyebrow">合同附件</div>
            <h2 id="attachment-preview-title">{{ attachmentPreviewItem?.file_name }}</h2>
            <p class="muted">{{ attachmentPreviewItem ? attachmentKindLabel(attachmentPreviewItem.preview_kind) : "附件" }}预览</p>
          </div>
          <button class="modal-close" aria-label="关闭预览" @click="closeAttachmentPreview">×</button>
        </div>
        <div v-if="attachmentPreviewLoading" class="attachment-preview-state">
          <div class="loading-spinner"></div>
          <strong>正在生成预览…</strong>
        </div>
        <div v-else-if="attachmentPreviewError" class="attachment-preview-state error-state">
          <strong>暂时无法预览此附件</strong>
          <span class="muted">{{ attachmentPreviewError }}</span>
          <button v-if="attachmentPreviewItem" class="secondary" @click="downloadContractAttachment(attachmentPreviewItem)">下载原文件</button>
        </div>
        <iframe
          v-else-if="attachmentPreviewUrl"
          class="attachment-preview-frame"
          :src="attachmentPreviewUrl"
          :title="`预览 ${attachmentPreviewItem?.file_name || '合同附件'}`"
        ></iframe>
        <div class="attachment-preview-footer">
          <span class="muted">预览内容为只读视图，原文件不会被修改。</span>
          <div class="actions">
            <button v-if="attachmentPreviewItem" class="secondary" @click="downloadContractAttachment(attachmentPreviewItem)">下载原文件</button>
            <button class="primary" @click="closeAttachmentPreview">关闭</button>
          </div>
        </div>
      </section>
    </div>
    <div v-if="importModalOpen" class="modal-backdrop import-modal-backdrop">
      <section class="modal-card import-modal" role="dialog" aria-modal="true" aria-labelledby="import-modal-title">
        <div class="modal-head">
          <div>
            <div class="eyebrow">基础数据导入</div>
            <h2 id="import-modal-title">导入{{ importResourceLabel(importResource) }}</h2>
            <p class="muted">先下载模板并校验，确认无误后一次性写入系统。</p>
          </div>
          <button class="modal-close" aria-label="关闭导入弹窗" :disabled="importLoading" @click="closeImport">×</button>
        </div>
        <div class="import-template-links">
          <div>
            <strong>只填写必要信息</strong>
            <span class="muted">支持电子表格（.xlsx）和逗号分隔文本（.csv），单文件最大 5MB。</span>
          </div>
          <button type="button" class="secondary" @click="downloadImportTemplate(importResource)">下载{{ importResourceLabel(importResource) }}模板</button>
        </div>
        <p v-if="importResource === 'labor_costs'" class="muted import-template-hint">项目名称须与系统一致；结转月份支持 2026-09 / 2026/9 / 2026年9月 / 202609；金额即入账金额。同一项目同一月份只允许一条未冲销结转单。</p>
        <label class="import-file-picker">
          <input type="file" accept=".xlsx,.csv" :disabled="importLoading" @change="selectImportFile" />
          <span class="import-file-picker-title">{{ importFile ? importFile.name : '选择导入文件' }}</span>
          <span class="muted">选择后点击“开始校验”查看导入预览</span>
        </label>
        <label v-if="importResource === 'labor_costs'" class="import-submit-check">
          <input v-model="importSubmitAfter" type="checkbox" :disabled="importLoading" />
          <span>导入后直接提交费用复核<small>不勾选则生成草稿，可到台账逐张提交</small></span>
        </label>
        <div v-if="importPreview" class="import-preview-area">
          <div class="import-success-summary" :class="importPreview.errors.length ? 'has-errors' : 'is-valid'">
            <strong>{{ importPreview.errors.length ? '校验未通过' : '校验通过，可确认导入' }}</strong>
            <span>共 {{ importPreview.total_rows }} 条，{{ importPreview.errors.length ? `有效 ${importPreview.valid_rows} 条` : `将导入 ${importPreview.valid_rows} 条` }}</span>
          </div>
          <div v-if="importPreview.preview.length" class="table-wrap import-preview-table-wrap">
            <table class="import-preview-table">
              <thead><tr><th>行号</th><th v-for="column in importColumns[importResource]" :key="column">{{ column }}</th></tr></thead>
              <tbody>
                <tr v-for="row in importPreview.preview" :key="String(row.row)">
                  <td>{{ row.row }}</td>
                  <td v-for="column in importColumns[importResource]" :key="column">{{ row[column] ?? '—' }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div v-if="importPreview.errors.length" class="import-error-list">
            <strong>需要修改以下内容后重新上传</strong>
            <div v-for="issue in importPreview.errors" :key="`${issue.row}-${issue.field}-${issue.message}`" class="import-error-row">
              <b>第 {{ issue.row }} 行</b><span>{{ issue.field }}</span><span>{{ issue.message }}</span>
            </div>
          </div>
        </div>
        <div class="form-footer">
          <button type="button" class="secondary" :disabled="importLoading" @click="closeImport">取消</button>
          <button type="button" class="primary" :disabled="importLoading || !importFile" @click="previewImport">{{ importLoading && !importPreview ? '正在校验…' : '开始校验' }}</button>
          <button type="button" class="primary import-confirm-button" :disabled="importLoading || !importFile || !importPreview || Boolean(importPreview.errors.length)" @click="executeImport">{{ importLoading && importPreview ? '正在导入…' : '确认导入' }}</button>
        </div>
      </section>
    </div>
    <nav
      class="mobile-nav"
      :class="{ 'mobile-nav-with-management': canManageAny }"
      aria-label="移动端导航"
    >
      <button
        class="mobile-nav-item"
        :class="{ active: page === 'workbench' }"
        @click="go('workbench')"
      >
        <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#home"></use></svg></span><span>工作台</span></button
      ><button
        class="mobile-nav-item"
        :class="{ active: ['worklogs', 'editor', 'detail'].includes(page) }"
        @click="go('worklogs')"
      >
        <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#worklogs"></use></svg></span><span>我的工时</span></button
      ><button
        class="mobile-nav-item"
        :class="{ active: ['approvals', 'approvalDetail'].includes(page) }"
        @click="go('approvals')"
      >
        <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#approvals"></use></svg></span><span>工时审批</span
        ><b v-if="pendingApprovals.length">{{
          pendingApprovals.length
        }}</b></button
      ><button
        class="mobile-nav-item"
        :class="{ active: page === 'reports' }"
        @click="go('reports')"
      >
        <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#dashboard"></use></svg></span><span>工时看板</span></button
      ><button
        v-if="canManageAny"
        class="mobile-nav-item"
        :class="{
          active: [
            'projects',
            'integrations',
            'adminWorklogs',
            'adminPermissions',
            'configuration',
          ].includes(page),
        }"
        @click="mobileManagementOpen = !mobileManagementOpen"
      >
        <span class="nav-glyph" aria-hidden="true"><svg viewBox="0 0 24 24"><use href="/menu-icons.svg#more"></use></svg></span><span>管理</span>
        <b v-if="mobileManagementItems.length">{{ mobileManagementItems.length }}</b>
      </button>
    </nav>
  </div>
</template>
