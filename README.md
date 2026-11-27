# 综合项目管理系统

面向项目负责人、工时审批人、出纳、经营管理人员和系统管理员的项目经营与工时管理平台。

系统以飞书组织架构为人员来源，使用飞书免登和飞书应用消息完成登录、待办提醒、审批结果通知与业务预警；业务数据在本系统内闭环，不依赖飞书审批实例。

当前后端版本：`3.0.105`。实际运行版本以 `/health` 返回值或 `backend/app/main.py` 中的 `API_VERSION` 为准。

## 功能概览

系统按四大部分组织：工作台、工时管理、项目管理、系统管理。

### 工作台

- 项目负责人视图：展示负责项目概况、预算执行、合同收付款提醒、应收应付、项目风险和待处理事项。
- 员工视图：展示本月工时填报情况、最近工时、审批状态和填报入口。
- 支持从首页快速进入填报工时、工时审批、合同收款、合同付款等高频操作。
- 问候语、日期和待办数量按当前登录人动态展示。

### 工时管理

- 我的工时：员工填报、查看、撤回未审批工时，驳回后可修改重提。
- 工时类型：研发项目工时、技术服务工时、观摩推广工时、市场营销工时、管理工时、其他工时。
- 项目类工时需要选择项目；非项目类工时不关联项目。
- 项目类工时采用二级审批：项目负责人审批 → 项目审批人审批；审批人为本人时自动切换为上级领导或配置的替代审批人。
- 非项目类工时按部门负责人、市场部门负责人等规则审批，直属上级优先来自飞书组织架构。
- 工时日期按国家法定工作日历计算，调休工作日计入，法定假日不计入。
- 同一人员同一天不允许重复填报工时，不同项目也不允许重复。
- 工时看板只保留工时分析口径：填报完成率、工时类型分布、项目类 / 非项目类占比、项目工时阶段占比、各项目阶段占比、部门投入排行、人员工时排行和明细导出。
- 工时台账支持管理员按日期、部门、人员、项目、状态筛选、分页、编辑和删除。
- 月度台账支持按项目汇总月工时、查看明细、导出和打印项目月度工时汇总表。

### 项目管理

- 项目主数据：项目编号、名称、类型、状态、负责人、所属部门、客户、是否允许工时填报等。
- 项目类型支持研发项目、经营项目等分类，预算项模板按项目类型配置。
- 项目状态支持预立项；预立项失败后可将关联工时批量转为管理工时并留痕。
- 预算项采用统一模板：人工费用，材料、设备采购，水、电、燃气费用，委托、分包、外包费用，差旅费用，包装、运输费用，租赁费、折旧费，其他费用。
- 人工成本通过人工成本结转进入项目成本；其他预算项通过合同付款和项目费用产生实际成本。
- 项目详情支持经营分析、基本信息、人员与工时、预算、合同与资金、操作记录等维度。
- 项目看板展示收入、成本、应收、应付、已收、已付、毛利、预警、人员成本、费用等经营指标。
- 支持项目数据导入，导入时按项目名称、客户/供应商名称等业务字段匹配。

### 合同、收付款与资金计划

- 项目合同分为收入合同和支出合同。
- 合同支持草稿、生效、完成、终止等状态。
- 合同阶段与收付款计划分离：收入合同阶段生成应收，支出合同阶段生成应付，合同收款单确认实际收款，合同付款单确认实际付款。
- 新增和编辑合同时即可上传附件，附件支持预览、下载、删除；Office 文件预览失败时可下载原文件。
- 合同收款、合同付款页面支持项目、合同、阶段、客户/供应商、日期、状态等筛选。
- 新建合同收款单时选择收入合同和阶段，自动带出客户与付款方信息。
- 新建合同付款单时选择支出合同和阶段，自动带出供应商或收款方账户信息；收款方也可以是个人。
- 收款单、付款单在未审批前可撤回。
- 审批通过后自动核减应收/应付，并增加已收/已付。
- 回款台账、付款计划和经营分析用于财务计划管理：
  - 回款台账按项目与收入合同汇总应收、已收、未收、本月计划和实际回款；
  - 付款计划支持支出合同阶段、项目费用和手工计划三种来源；
  - 回款计划和付款计划本身不走审批；
  - 经营分析独立展示收付趋势、风险项目、加急付款、资金净流入等。

### 项目费用与审批流程

- 项目费用覆盖差旅费用、无合同发票费用、其他费用等场景。
- 项目费用可保存草稿、提交审批、撤回、驳回后重提。
- 附件非强制必填，新增时即可暂存上传。
- 金额字段支持含税金额和未税金额，允许手工调整未税金额，避免差旅等多税率票据被系统强制按单一税率反算。
- 审批流程采用“流程模板 + 审批岗位 + 项目角色 + 飞书直属上级”的动态解析方式，不把人员写死在代码里。
- 合同付款、费用付款、报销款使用统一付款类审批流程。
- 差旅费用和普通费用可配置不同审批路径，流程末尾包含出纳付款节点。
- 审批记录、操作日志和通知记录保留可追溯历史。

### 客户、供应商与导入

- 客户管理维护客户名称、简称、统一社会信用代码、联系人、地址、银行账户、开票信息等核心资料。
- 供应商管理维护供应商名称、简称、统一社会信用代码、联系人、地址、默认收款账户等核心资料。
- 客户和供应商编码由系统自动生成。
- 支持客户、供应商、合同、人工成本等模板导入。
- 合同导入填写项目名称、合同类型中文、客户/供应商名称等业务信息，系统自动匹配内部编码。

### 系统管理

- 集成与通知：飞书连接状态、组织架构同步、同步记录、通知策略、通知中心、失败通知重试。
- 管理员管理采用“角色 + 菜单 + 操作权限 + 数据范围”模式。
- 数据范围支持本人、本人部门、本人及下级部门、指定部门、全部数据等模式。
- 基础配置维护项目类型、项目状态、项目阶段、工时类型、合同分类、收付款方式、工作日历等配置项。
- 人员成本为独立菜单，支持按部门、人员筛选和分页维护。
- 工作日历支持维护国家法定假日和调休工作日。

## 技术栈

- 后端：FastAPI、SQLAlchemy、Pydantic。
- 数据库：默认 SQLite，可通过 `DATABASE_URL` 切换到其他 SQLAlchemy 支持的数据库。
- 前端：Vue 3、TypeScript、Vite、ECharts。
- 部署：Docker Compose，Nginx 提供前端静态资源和 API 反向代理。
- 时区：统一使用 `Asia/Shanghai`，后端时间工具集中在 `backend/app/time_utils.py`。

## 目录结构

```text
backend/                  FastAPI 后端代码
frontend/                 Vue 前端代码
frontend/public/templates 导入模板
deploy/                   Docker Compose、Nginx 和 Dockerfile
docs/                     需求、设计、原型、变更记录
tools/nas-deploy-mcp/     NAS 部署 MCP 工具
```

主要文档入口：

- [docs/00-document-index.md](docs/00-document-index.md)
- [docs/v3.0/01-prd.md](docs/v3.0/01-prd.md)
- [docs/v3.0/02-product-design.md](docs/v3.0/02-product-design.md)
- [docs/v3.0/03-system-design.md](docs/v3.0/03-system-design.md)
- [docs/v3.0/07-change-log.md](docs/v3.0/07-change-log.md)

## 本地开发

### 后端

```powershell
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

健康检查：

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

### 前端

```powershell
cd frontend
pnpm install
pnpm dev
```

默认访问：

- 前端开发地址：[http://127.0.0.1:5173](http://127.0.0.1:5173)
- 后端 API 地址：[http://127.0.0.1:8000](http://127.0.0.1:8000)

## 构建

```powershell
cd frontend
pnpm build
```

构建产物位于：

```text
frontend/dist/
```

项目根目录也会在部署流程中使用 `dist/` 作为 Nginx 静态资源目录。

## 测试

项目根目录运行：

```powershell
& .\.venv\Scripts\python.exe -m pytest
```

当前回归测试集包含 130+ 个用例。`pytest.ini` 已配置 `pythonpath=backend`，根目录 `conftest.py` 会将测试数据库指向一次性临时库，不会读写生产或开发库。

常用快速验证：

```powershell
& .\.venv\Scripts\python.exe -m compileall backend\app
& .\.venv\Scripts\python.exe -m pytest backend\tests\test_v3_migration.py
cd frontend
pnpm build
```

## Docker 部署

生产部署文件位于 `deploy/`。

```powershell
docker compose -f deploy/docker-compose.yml up -d --build
```

默认端口：

- Web：`8088`
- 后端容器内部：`8000`

默认数据卷：

```text
xinye-workhours-data:/app/data
```

生产 Compose 已设置：

```yaml
TZ: Asia/Shanghai
DATABASE_URL: sqlite:////app/data/workhours.db
```

常用环境变量：

```dotenv
FEISHU_MODE=mock
FEISHU_APP_ID=
FEISHU_APP_SECRET=
FEISHU_SESSION_SECRET=
FEISHU_NOTIFICATION_MODE=mock
FEISHU_ROBOT_WEBHOOK=
SYSTEM_ADMIN_USER_IDS=
SYSTEM_PUBLIC_URL=http://192.168.112.188:8088
CORS_ORIGINS=http://192.168.112.188:8088
SEED_DEMO_DATA=false
SEED_DEMO_CUSTOMER=false
```

附件默认保存在后端数据卷：

```text
/app/data/contract-attachments
/app/data/cash-attachments
/app/data/project-expense-attachments
```

## NAS 部署 MCP

`tools/nas-deploy-mcp/` 提供一个本项目专用的 stdio MCP Server，用于通过 SSH 发布和检查部署目录。

它只管理固定部署目录，不提供任意远程 Shell。发布流程包含：

1. 前端构建；
2. 上传前端产物、后端代码和部署文件；
3. 创建远端备份；
4. Docker Compose 配置检查；
5. 重建或复用运行时镜像；
6. 重建 backend/frontend 容器；
7. `/health` 检查。

详细说明见：

- [tools/nas-deploy-mcp/README.md](tools/nas-deploy-mcp/README.md)

## 飞书集成

### 登录与组织同步

系统支持两种模式：

```dotenv
FEISHU_MODE=mock
FEISHU_MODE=app
```

`mock` 用于本地开发和演示；`app` 使用飞书应用真实登录、组织同步和用户匹配。

真实飞书模式需要配置：

```dotenv
FEISHU_MODE=app
FEISHU_APP_ID=cli_xxx
FEISHU_APP_SECRET=xxx
FEISHU_SESSION_SECRET=随机长字符串
SYSTEM_PUBLIC_URL=http://你的系统访问地址
CORS_ORIGINS=http://你的系统访问地址
```

首次接入飞书时，系统支持将第一个成功登录并同步到本地的飞书用户设为管理员；生产环境也可以通过 `SYSTEM_ADMIN_USER_IDS` 显式指定管理员本地用户 ID。

### 飞书通知

通知模式：

```dotenv
FEISHU_NOTIFICATION_MODE=mock
FEISHU_NOTIFICATION_MODE=webhook
FEISHU_NOTIFICATION_MODE=app
```

- `mock`：只记录，不真实发送；
- `webhook`：发送到飞书机器人 Webhook；
- `app`：通过飞书应用消息给具体审批人或相关人员发送互动卡片。

应用消息需要：

- 飞书应用已发布；
- 审批人或接收人在应用可用范围内；
- 用户已完成组织同步并有可用 `open_id`；
- 应用具备发送机器人消息相关权限。

飞书卡片点击后会通过系统链接进入对应业务详情或审批页面。

## 权限模型

系统权限由三层组成：

1. 菜单权限：控制能看到哪些模块；
2. 操作权限：控制新增、编辑、删除、导入、导出、审批、重试通知等按钮；
3. 数据范围：控制能访问本人、部门、下级部门、指定部门或全部数据。

前端会根据权限隐藏入口，后端接口也会再次校验权限。不要只依赖前端隐藏按钮来保护敏感数据。

## 数据与安全说明

- 银行账号默认脱敏展示，只有具备相关权限的人员可查看完整值。
- 合同附件、收付款凭证、费用附件存储在后端数据卷中，需要登录和权限校验后访问。
- 已审批收付款、费用、工时等关键数据保留审批和操作记录。
- 权限变更、业务新增/修改/审批/驳回/冲销等行为写入审计或操作日志。
- 不要将飞书 `APP_SECRET`、数据库文件、生产 `.env`、附件目录提交到 Git。

## 导入模板

模板位于：

```text
frontend/public/templates/
```

当前包含：

- `customer-import-template.xlsx`
- `supplier-import-template.xlsx`
- `contract-import-template.xlsx`
- `labor-cost-import-template.xlsx`

构建后可在对应页面通过导入入口下载。

## 版本控制与换行

仓库使用 Git 管理。`.gitattributes` 强制 Docker、Nginx、Compose、Shell 等部署相关文件使用 LF。不要移除这些规则，否则在 NAS 或 Linux Docker 环境中可能出现构建失败。

当前主分支为 `main`，远端仓库：

```text
https://github.com/dutyangSinye/projectManage
```

## 当前边界

- 本系统是项目经营管理台账，不是财务总账、网银系统或发票系统。
- 合同收付款审批通过只确认项目经营数据，不直接发起银行转账。
- 飞书用于登录、组织同步和消息提醒；业务审批状态以本系统为准。
- 当前版本不提供任意拖拽式 BPMN 流程设计，审批流程采用版本化流程模板和动态审批岗位配置。
