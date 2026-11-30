# 综合项目管理系统

面向项目负责人、工时审批人、出纳、经营管理人员和系统管理员的项目经营与工时管理平台。

系统以飞书组织架构为人员来源，使用飞书免登和飞书应用消息完成登录、待办提醒、审批结果通知与业务预警；业务数据在本系统内闭环，不依赖飞书审批实例。

当前后端版本：`3.0.105`。实际运行版本以 `/health` 返回值或 `backend/app/core/config.py` 中的 `API_VERSION` 为准。

## 功能概览

系统按四大部分组织：工作台、工时管理、项目管理、系统管理。

### 工作台

- 项目负责人视图：展示负责项目概况、预算执行、合同收付款提醒、应收应付、项目风险和待处理事项。
- 员工视图：展示本月工时填报情况、最近工时、审批状态和填报入口。
- 支持从首页快速进入填报工时、工时审批、合同收款、合同付款及差旅费标准查询（`/travel.html`）等高频入口。
- 问候语、日期和待办数量按当前登录人动态展示。

### 工时管理

- 我的工时：员工填报、带入上次工时、查看、撤回未审批工时，驳回后可修改重提。
- 工时类型：研发项目工时、技术服务工时、观摩推广工时、市场营销工时、管理工时、其他工时。
- 项目类工时（研发项目 / 技术服务）仅允许选择当前填报人所在有效名单内的项目，并受项目人天预算控制；非项目类工时不关联项目。
- 项目类工时采用二级审批：项目负责人审批 → 项目审批人审批；审批人为本人时自动切换为上级领导或配置的替代审批人。
- 非项目类工时按部门负责人、市场部门负责人等规则审批，直属上级优先来自飞书组织架构。
- 工时日期按国家法定工作日历计算，调休工作日计入，法定假日不计入。
- 同一人员同一天不允许重复填报工时，不同项目也不允许重复。
- 工时看板只保留工时分析口径：填报完成率、工时类型分布、项目类 / 非项目类占比、项目工时阶段占比、各项目阶段占比、部门投入排行、人员工时排行和明细导出。
- 工时台账支持管理员按日期、部门、人员、项目、状态筛选、分页、编辑和删除。
- 月度台账支持按项目汇总月工时、查看明细、导出和打印项目月度工时汇总表（打印表按 `1 天 = 8 小时` 换算并含项目负责人/考勤员签字栏）。

### 项目管理

- 项目主数据：项目编号、名称、分类（项目大类 / 小类）、状态、负责人、所属部门、客户、是否允许工时填报等。
- 项目人员与人天预算：支持全组织跨部门选择项目成员、软移除与负责人锁定；支持独立维护项目人天预算并实时统计已占用/剩余人天。
- 项目状态支持预立项；预立项失败后可将关联工时批量转为管理工时并留痕。
- 预算项采用统一 8 项模板：人工费用，材料、设备采购，水、电、燃气费用，委托、分包、外包费用，差旅费用，包装、运输费用，租赁费、折旧费，其他费用。
- 人工成本通过「人工成本结转」单据进入项目成本；其他预算项通过合同付款和项目费用产生实际成本。
- 项目详情支持经营分析、基本信息、人员与工时、预算、合同与资金、操作记录等维度。
- 项目看板展示收入、成本、应收、应付、已收、已付、毛利、预警、人员成本、费用等经营指标。
- 支持项目数据导入，导入时按项目名称、客户/供应商名称等业务字段匹配。

### 合同、收付款与资金计划

- 项目合同分为收入合同和支出合同，支持草稿、生效、完成、终止等状态。
- 合同阶段与收付款计划分离：收入合同阶段生成应收，支出合同阶段生成应付，合同收款单确认实际收款，合同付款单确认实际付款；支出合同阶段支持维护付款申请时间并汇总最后审批完成时间。
- 新增和编辑合同时即可上传附件，附件支持在线预览（含 Office 转 PDF）、下载、删除；预览失败时可下载原文件。
- 合同收款、合同付款页面支持项目、合同、阶段、客户/供应商、日期、状态等筛选；新建单据自动带出往来单位与账户信息（付款收款方支持个人），未复核前可撤回。
- 复核通过后自动核减应收/应付，并写入不可变项目经营流水。
- 回款台账、付款计划、经营分析与支出合同经营分析用于资金与付款管理：
  - 回款台账按项目与收入合同汇总应收、已收、未收、本月计划和实际回款；
  - 付款计划支持支出合同阶段、项目费用和手工计划三种来源；
  - 回款计划和付款计划本身不走审批；
  - 经营分析独立展示收付趋势、风险项目、加急付款、资金净流入等；
  - 支出合同经营分析按公司范围、供应商、项目和合同汇总合同金额、已付、审批中、待付、当前阶段待付及按合同分组的阶段明细。

### 项目费用、人工成本结转与费用复核

- 项目费用（非人工费用）与人工成本结转共用成本单据体系，支持草稿、提交复核、撤回、驳回重提与通过后冲销。
- 附件非强制必填，新增时即可暂存上传。
- 金额字段支持含税金额、税率、税额和未税金额，允许手工调整未税金额，避免差旅等多税率票据被强制按单一税率反算。
- 合同付款、项目费用与人工成本结转统一采用基于**复核岗位**的一级费用复核机制；复核通过后写入项目流水并计入项目实际成本。
- 复核记录、操作日志和通知记录保留完整可追溯历史。

### 客户、供应商与导入

- 客户管理维护客户名称、简称、统一社会信用代码、联系人、地址、银行账户、开票信息等核心资料。
- 供应商管理维护供应商名称、简称、统一社会信用代码、联系人、地址、默认收款账户等核心资料。
- 客户和供应商编码由系统自动生成。
- 支持客户、供应商、合同、人工成本等模板导入。
- 合同导入填写项目名称、合同类型中文、客户/供应商名称等业务信息，系统自动匹配内部编码。

### 系统管理

- 集成与通知：飞书连接状态、组织架构同步、同步记录、通知策略（含定时填报提醒与 T-1 补漏提醒）、通知中心、失败通知重试。
- 权限管理采用“角色 + 菜单 + 操作权限 + 数据范围”RBAC 模式。
- 数据范围支持仅本人、负责项目、本部门及下级部门、全部数据等模式。
- 复核岗位独立配置参与费用复核的审批岗位成员。
- 基础配置维护项目分类树、项目状态、项目阶段、工时类型、工作状态及国家法定工作日历（法定假日与调休工作日）。

## 技术栈

- 后端：FastAPI、SQLAlchemy 2、Pydantic。
- 数据库：默认 SQLite（连接层自动启用 `WAL`、`busy_timeout=5000`、`synchronous=NORMAL`），可通过 `DATABASE_URL` 切换到其他 SQLAlchemy 支持的数据库。
- 前端：Vue 3、TypeScript（启用 `vue-tsc --noEmit` 严格类型检查）、Vite、ECharts（按需引入）。
- 部署：Docker Compose，Nginx 提供前端静态资源（已开启 gzip 压缩与 `/assets/` 不可变强缓存）和 API 反向代理；独立运行时镜像预装 LibreOffice 与中文字体支持 Office 附件预览。
- 时区：统一使用 `Asia/Shanghai`，后端时间工具位于 `backend/app/time_utils.py`，前端时间工具位于 `frontend/src/utils/datetime.ts`。

## 目录结构

```text
backend/
  app/
    core/                      配置常量（config.py）与认证/中间件（auth.py）
    db/                        数据库连接与 SQLite PRAGMA 配置（session.py）、ORM 模型（models.py）
    services/                  飞书适配器与 Token 缓存（feishu.py）、部门树索引（department_index.py）
    schemas.py                 Pydantic 请求与响应模型
    time_utils.py              Asia/Shanghai 时间工具
    main.py                    FastAPI 应用入口、lifespan 与 API 路由
  tests/                       回归测试集（含 OpenAPI 契约测试与工程加固测试）
frontend/
  src/
    api/                       统一 HTTP 客户端（client.ts）与错误码文案映射（errors.ts）
    utils/                     时区与日期工具（datetime.ts）
    App.vue                    应用主视图
    styles.css                 全局与响应式样式
  public/templates/            Excel 导入模板
  public/travel.html           差旅费标准查询单页
deploy/                        Docker Compose、Nginx 配置、应用与运行时 Dockerfile
docs/                          需求、设计、原型、变更记录
tools/nas-deploy-mcp/          NAS 受控部署 MCP 工具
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

构建脚本会先执行 `vue-tsc --noEmit -p tsconfig.app.json` 做 `.vue` 与 TypeScript 严格类型检查，通过后再运行 `vite build`。构建产物位于：

```text
frontend/dist/
```

项目根目录也会在部署流程中使用 `dist/` 作为 Nginx 静态资源目录。

## 测试

项目根目录运行：

```powershell
& .\.venv\Scripts\python.exe -m pytest
```

当前回归测试集包含 **137 个用例**（含 209 个路由的 OpenAPI 契约测试 `test_openapi_contract.py` 与 SQLite/密钥/Token 缓存加固测试 `test_hardening.py`）。`pytest.ini` 已配置 `pythonpath=backend`，根目录 `conftest.py` 会将测试数据库指向一次性临时库并在会话结束时释放连接，不会读写生产或开发库。

常用快速验证：

```powershell
& .\.venv\Scripts\python.exe -m compileall backend\app
& .\.venv\Scripts\python.exe -m pytest backend\tests\test_v3_migration.py backend\tests\test_hardening.py backend\tests\test_openapi_contract.py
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
SQLITE_FOREIGN_KEYS=false
SEED_DEMO_DATA=false
SEED_DEMO_CUSTOMER=false
```

说明：当 `FEISHU_MODE=app` 时，`FEISHU_SESSION_SECRET` 必须配置为不少于 16 位的非默认随机字符串，否则服务启动会直接报错以防止弱密钥运行；飞书 `tenant_access_token` 与 `app_access_token` 已启用进程内 TTL 缓存。

附件默认保存在后端数据卷：

```text
/app/data/contract-attachments
/app/data/cash-attachments
/app/data/project-expense-attachments
/app/data/project-cost-attachments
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
- `FEISHU_MODE=app` 强制校验会话密钥强度，且 `/api/v1/integrations/health` 等业务接口均要求有效登录态。
- 不要将飞书 `APP_SECRET`、数据库文件、生产 `.env`、附件目录及 `security-logs/` 提交到 Git。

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
