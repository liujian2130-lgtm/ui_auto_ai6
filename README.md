# Python + Playwright + Pytest Web UI 自动化测试框架

基于 Python、Playwright、Pytest 的 Web UI 自动化基础设施，采用 POM 页面对象模型，使用 Allure 生成报告、Loguru 管理日志。浏览器默认以有头模式启动，便于观察执行过程。

当前仓库包含框架基础设施、**TC001 用户登录**、**Order002 订单号查询**、**Bill001 供应商应付账单号查询**和 **Qfen001 清分单导出功能**用例。真实登录状态快照仍需按需单独生成。

## 环境要求

- Python 3.10 及以上版本。
- 已安装项目依赖，并安装了对应的 Playwright 浏览器。
- 如需生成可浏览的 Allure HTML 报告，还需要 Java 运行环境和 Allure CLI。Allure CLI 不是 Python 包，不能通过 `requirements.txt` 安装；请将 `allure` 命令加入 `PATH`，并用 `allure --version` 验证。安装说明见 [Allure 官方文档](https://allurereport.org/docs/install/)。

## 安装

在项目根目录打开 PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
allure --version
```

如切换到其他浏览器，需要安装对应浏览器二进制：

```powershell
.\.venv\Scripts\python.exe -m playwright install firefox
.\.venv\Scripts\python.exe -m playwright install webkit
```

浏览器默认安装到 Playwright 的标准目录。如果系统已经设置了 `PLAYWRIGHT_BROWSERS_PATH`，但该目录不可写或其中的浏览器版本与当前 Playwright 不匹配，可以在当前 PowerShell 会话改用工作区内可写目录，再安装和运行：

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = "$PWD\.playwright-browsers"
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe run.py
```

也可以激活虚拟环境后使用 `python`、`pytest` 和 `playwright` 命令：

```powershell
.\.venv\Scripts\Activate.ps1
```

如果 PowerShell 执行策略阻止激活，直接使用 `.venv\Scripts\python.exe` 即可。

下文示例默认虚拟环境已经激活；如果未激活，请把示例中的 `python` 换成 `.\.venv\Scripts\python.exe`。

## 运行

### 统一入口

```powershell
python run.py
```

该命令执行 `testcases/` 下的用例，并在结束后调用 Allure CLI，把报告生成到 `reports/allure-report/`。未识别的参数会原样传给 pytest：

```powershell
python run.py testcases/test_login.py
python run.py -m login
python run.py testcases/test_order_query.py
python run.py -m order
python run.py testcases/test_supplier_bill_query.py
python run.py -m bill
python run.py testcases/test_clearing_bill_export.py
python run.py -m clearing
```

只执行测试、不生成 HTML 报告：

```powershell
python run.py --no-report
```

当本机未安装 Allure CLI 时，完整运行会保留 `reports/allure-results/` 中的原始结果，打印处理提示，并返回非零退出码；此时可以用 `--no-report` 单独确认测试结果。直接执行 `pytest` 只会生成 Allure 原始结果，不会生成 HTML 报告。

默认有头执行。需要无头执行时显式设置环境变量：

```powershell
$env:HEADLESS = "true"
python run.py
```

### 报告与日志

- `reports/allure-results/`：pytest 和 Allure 集成生成的原始结果，每次运行前清理。
- `reports/allure-report/`：`run.py` 生成的 HTML 报告，每次生成前清理该目录。
- `reports/screenshots/`：测试失败时自动保存的截图。
- `logs/run_<时间戳>_<进程号>.log`：每次运行的 Loguru 文件日志。文件按 10 MB 轮转并保留 14 天。

Allure 报告不能直接双击 `reports\allure-report\index.html` 查看：浏览器会通过 `file://` 打开页面，并拦截报告向同目录 `widgets` 发起的请求，页面会显示 `500 Failed to fetch`。报告必须通过 HTTP 地址访问。

### 查看报告

**方式一：双击启动器（无需安装 Allure CLI）**

双击项目根目录的 `view_report.cmd`。它会使用项目虚拟环境启动一个只监听 `127.0.0.1` 的临时 HTTP 服务，并尝试自动打开浏览器。窗口会一直停在“服务正在运行”的状态，这**不是卡住**，而是服务在等待浏览器请求；请到窗口中显示的地址查看报告，如果浏览器没有自动弹出，手动复制该地址到浏览器打开即可。关闭窗口或按 `Ctrl+C` 即停止服务。默认使用 8765 端口，被占用时会自动改用其他端口并打印实际地址。

等价的手动命令是：

```powershell
.\.venv\Scripts\python.exe serve_report.py
```

服务启动后，也可以手动访问窗口中打印的 `http://127.0.0.1:<端口>/`。

**方式二：安装 Allure CLI 后查看**

Allure CLI 能同时生成报告和启动查看服务，但它需要单独安装并加入 `PATH`：

```powershell
allure open "reports\allure-report"
```

用例执行或前置准备失败时，框架会在关闭页面前截取全页 PNG，并作为附件写入 Allure。截图或清理本身出错时只记录警告，不会覆盖原始测试失败。测试通过时不会自动截图。

## 环境变量

框架从进程环境读取配置，不自动加载 `.env` 文件。设置后对当前 PowerShell 会话生效，例如：

```powershell
$env:BASE_URL = "http://127.0.0.1:8000"
$env:BROWSER = "chromium"
$env:HEADLESS = "false"
python run.py
```

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `BASE_URL` | `https://sit-fss.robotees.tech` | 目标系统入口，必须包含 `http://` 或 `https://` 和主机名。默认指向当前 SIT 财务中心，可通过环境变量覆盖。 |
| `BROWSER` | `chromium` | `chromium`、`firefox` 或 `webkit`。 |
| `HEADLESS` | `false` | 默认有头；仅显式设置为 `true`（或 `1`/`yes`/`on`）时无头。 |
| `ACTION_TIMEOUT_MS` | `20000` | 页面操作和公共 UI 断言的等待时间，单位毫秒。SIT 登录后跳转曾出现约 7 秒延迟，因此默认值留有余量。 |
| `NAVIGATION_TIMEOUT_MS` | `30000` | 页面导航超时，单位毫秒。 |
| `STEP_WAIT_MS` | `1000` | 每次 `BasePage` 页面操作（打开页面、点击、填写）后的固定间隔等待时间，单位毫秒；默认每个操作步骤之间等待 1 秒。 |
| `AUTH_STATE_PATH` | `testdata/auth/storage_state.json` | 登录状态快照路径；相对路径以项目根目录为基准。 |
| `LOGIN_USERNAME` | 未设置 | TC001 登录用户名；与 `LOGIN_PASSWORD` 同时设置时优先于本地 JSON 数据文件。 |
| `LOGIN_PASSWORD` | 未设置 | TC001 登录密码；与 `LOGIN_USERNAME` 同时设置时优先于本地 JSON 数据文件。 |

非法浏览器名称、非绝对 URL、非正整数超时或无法识别的布尔值会在测试开始前产生明确错误。`BASE_URL` 覆盖为相对地址时，`BasePage.goto()` 也会直接报配置错误，而不是访问空地址。

## TC001 用户登录用例与凭据

用例位于 `testcases/test_login.py`，页面对象为 `pages/login_page.py`，通过 `login_page` Fixture 注入。执行步骤为打开登录页、输入手机号码和密码、点击“登录系统”，最后检查：

- 页面地址进入 `/#/dashboard`；
- 页面顶部显示“用户菜单”；
- 页面显示“功能入口”标题。

默认被测地址是 `https://sit-fss.robotees.tech`，登录入口为 `/#/login`。TC001 使用独立未登录 Context 完成整个测试套件唯一的一次真实登录，登录成功后把存储状态保存到会话级 `session_auth`，供 Order002、Bill001 和 Qfen001 复用。单独执行业务用例时，`logged_in_page` Fixture 会在准备阶段自动登录一次，不会重复登录。

登录凭据按以下顺序读取，**密码不会写入日志**：

1. 如果设置了 `LOGIN_USERNAME` 或 `LOGIN_PASSWORD` 中任意一个，则必须两者同时设置且非空，优先使用环境变量。
2. 否则读取被 Git 忽略的 `testdata/auth/login.json`。文件格式：

```json
{
  "username": "<手机号码>",
  "password": "<登录密码>"
}
```

缺少文件、字段或 JSON 无效时，使用 `login_credentials` 的用例会在 Fixture 准备阶段失败并给出明确提示。请勿把真实凭据提交到版本库；共享或 CI 环境建议仅通过环境变量注入。`login_credentials` Fixture 的调试输出不包含密码。

## Order002 订单号查询用例

用例位于 `testcases/test_order_query.py`，涉及以下页面对象和 Fixture：

- `DashboardPage`：通过已登录会话打开功能入口并点击“结算中心”模块；
- `OrderFulfillmentPage`：在应收管理下选择“订单履约记录”，填写“萝卜头订单号”并点击查询。

测试流程为：复用登录会话打开财务系统 → 选择结算中心 → 进入应收管理——订单履约记录 → 输入订单号 → 点击查询。登录只由 TC001 或 `logged_in_page` Fixture 执行一次。结果校验包含两项：

- 结果表格中存在包含目标订单号的记录；
- 查询结果分页总数为“共 1 条”。

订单号保存在 `testdata/order_query.json` 的 `robo_order_no` 字段中。本用例使用页面默认的交易完成时间范围；如果 SIT 的默认日期范围不再覆盖订单日期，或该订单号不再唯一存在，需要同步调整测试数据或日期筛选条件。

## Bill001 供应商应付账单号查询用例

用例位于 `testcases/test_supplier_bill_query.py`，涉及以下页面对象和 Fixture：

- `DashboardPage`：通过已登录会话打开功能入口并点击“结算中心”模块；
- `SupplierBillPage`：在应付管理下选择“供应商应付账单”，填写“应付账单号”并点击查询。

测试流程为：复用登录会话打开财务系统 → 选择结算中心 → 进入应付管理——供应商应付账单 → 输入应付账单号 → 点击查询。登录只由 TC001 或 `logged_in_page` Fixture 执行一次。结果校验包含两项：

- 结果表格中存在包含目标应付账单号的记录；
- 查询结果分页总数为“共 1 条”。

应付账单号保存在 `testdata/supplier_bill_query.json` 的 `payable_bill_no` 字段中。本用例使用页面默认的日期筛选条件；如果 SIT 的默认日期范围不再覆盖账单日期，或该账单号不再唯一存在，需要同步调整测试数据或日期筛选条件。

## Qfen001 清分单导出功能用例

用例位于 `testcases/test_clearing_bill_export.py`，涉及以下页面对象和 Fixture：

- `DashboardPage`：通过已登录会话打开功能入口并点击“结算中心”模块；
- `ClearingBillPage`：在应付管理下选择“清分单管理”，点击“导出”按钮提交当前页面数据导出任务。

测试流程为：复用登录会话打开财务系统 → 选择结算中心 → 进入应付管理——清分单管理 → 点击导出按钮，导出当前页面数据。结果校验包含两项：

- 页面地址跳转到导入导出页 `/#/module/settlement/import-export`；
- 面包屑导航中显示“导入导出”，确认已进入导出页面。

点击导出后系统会提示“已提交导出任务，请到导入导出页查看并下载”。本用例只验证成功跳转到导出页面，不依赖导出任务异步完成后的数据行，也不执行文件下载。

## 目录结构

```text
common/      配置、Loguru 初始化、浏览器生命周期、截图和公共断言
pages/       BasePage 提供通用操作；LoginPage 等业务页面类定义定位器和动作
testcases/   测试用例：test_login.py（TC001）、test_order_query.py（Order002）、test_supplier_bill_query.py（Bill001）和 test_clearing_bill_export.py（Qfen001）
testdata/    测试数据和登录状态快照（真实凭据和状态文件不提交版本库）
fixtures/    浏览器、页面、页面对象、登录凭据和登录状态 Fixture
logs/        运行日志
reports/     Allure 原始结果、HTML 报告和失败截图
run.py       统一执行入口和报告生成
serve_report.py  本地 Allure 报告 HTTP 服务（仅监听 127.0.0.1）
view_report.cmd  双击启动报告查看服务并打开浏览器
```

## Fixture 与执行流程

| Fixture | 作用域 | 说明 |
| --- | --- | --- |
| `settings` | session | 校验后的环境配置。 |
| `browser` | session | 复用同一个 Playwright Browser，会话结束时关闭；启动只完成一部分时也会清理。 |
| `page` | function | 每个用例独立的 Context 和 Page，不加载登录状态。 |
| `logged_in_page` | function | 每个业务用例独立的 Context 和 Page，加载测试会话内单次登录产生的状态；如果会话中还没有登录状态，会先执行一次登录。 |
| `authenticated_page` | function | 每个用例独立的 Context 和 Page，加载已保存的登录状态快照。 |
| `session_auth` | session | 保存 TC001 登录成功后捕获的 Cookie 和 Local Storage，供后续业务用例复用。 |
| `base_page` | function | 将当前 `page` 注入 `BasePage`。 |
| `login_page` | function | 将当前 `page` 注入 `LoginPage`，供登录用例使用。 |
| `login_credentials` | session | 从环境变量或本地忽略文件读取登录测试数据；密码不出现在调试表示中。 |
| `dashboard_page` | function | 将当前 `logged_in_page` 注入 `DashboardPage`，用于选择功能模块。 |
| `order_fulfillment_page` | function | 将当前 `logged_in_page` 注入 `OrderFulfillmentPage`，用于应收管理下的订单查询。 |
| `robo_order_no` | session | 从 `testdata/order_query.json` 读取萝卜头订单号。 |
| `supplier_bill_page` | function | 将当前 `logged_in_page` 注入 `SupplierBillPage`，用于应付管理下的供应商应付账单查询。 |
| `payable_bill_no` | session | 从 `testdata/supplier_bill_query.json` 读取应付账单号。 |
| `clearing_bill_page` | function | 将当前 `logged_in_page` 注入 `ClearingBillPage`，用于应付管理下的清分单查询和导出。 |
| `ui_assert` | function | 使用配置超时的公共 UI 断言。 |

用例级 Context 可以隔离 Cookie、Local Storage 和页面状态。会话级共享浏览器进程和一次登录得到的会话状态，但不会共享页面。pytest 收集阶段会通过 `pytest_collection_modifyitems` 把标记为 `login` 的用例排在最前，由 TC001 完成唯一一次真实登录；后续 Order002、Bill001、Qfen001 使用 `logged_in_page` 从该状态创建新 Context，不再提交登录表单。当前页面对象 Fixture 位于 `fixtures/pages.py`；后续页面对象也应增加各自的 Fixture，不需要通用反射式页面工厂。

## 登录状态

### 会话内单次登录

整个测试套件默认只登录一次：TC001 完成登录并校验成功后，`session_auth` 捕获 `storage_state`；之后 Order002、Bill001、Qfen001 通过 `logged_in_page` 创建各自独立的 Context 并加载该状态。单独执行业务用例（例如 `python run.py -m bill`）时，`logged_in_page` 会在会话中自动登录一次并缓存状态，后续用例继续复用。当前只处理手机号密码登录，不实现验证码、SSO 或令牌刷新。

### 外部登录状态快照

`authenticated_page` 是另一套可选的**文件快照**机制，用于明确需要从外部文件加载登录状态、且不走 TC001/Fixture 登录流程的场景。使用前，在已激活虚拟环境且能运行 `playwright` 命令的终端中生成快照：

```powershell
playwright codegen --save-storage="testdata/auth/storage_state.json" <登录地址>
```

在打开的浏览器中完成登录并关闭浏览器，快照即会保存。之后：

- `page` 始终是未加载快照的全新 Context。
- `authenticated_page` 加载快照；如果文件不存在，会在 Fixture 准备阶段失败并显示生成命令，不会静默跳过或返回未登录页面。
- 用例对 Cookie 或 Local Storage 的修改不会回写到快照，也不会影响其他用例。
- 快照过期后，当前框架不会自动刷新，需要重新生成或后续实现业务登录 Fixture。
- 快照可能包含 Cookie、令牌等敏感信息，已加入 `.gitignore`，不要提交或写入日志。

## 添加业务页面和用例

1. 在 `pages/` 下为每个页面新增一个类，继承 `BasePage`。定位器只定义在页面类中，操作使用 Playwright 自带的自动等待；可以参考 `LoginPage`。不要使用固定 `sleep`。需要统一日志或组合动作时，再在 `BasePage` 中增加公共方法，不必逐个重写 Playwright API。
2. 在 `testcases/` 下新增 `test_*.py` 测试文件，用例较多时再按需拆分目录。业务步骤和结果判断放在用例中，用例中不出现具体选择器；`testcases/test_login.py` 是当前接入示例。
3. 在 `fixtures/` 中为复用的页面对象增加 Fixture，例如 `fixtures/pages.py` 中的 `login_page`。
4. 结果断言优先使用 `ui_assert`，纯数据条件可以使用 Python `assert`。默认不记录密码、令牌或输入框内容。
5. 按需使用 `allure.epic`、`allure.feature`、`allure.story`、`allure.title` 和 `allure.step` 组织报告。可以查看 TC001、Order002、Bill001 或 Qfen001 的接入方式。
6. 需要验证登录流程的用例使用全新的 `page` 和 `login_page`；依赖已登录状态的业务用例使用 `logged_in_page` 对应的页面对象 Fixture，直接复用会话内单次登录状态，不要在每个业务用例中重复调用登录。只有明确需要外部快照文件的用例才使用 `authenticated_page`。

当前测试集包含 TC001 用户登录、Order002 订单号查询、Bill001 供应商应付账单号查询和 Qfen001 清分单导出功能四个业务用例。

## 已知边界

- 当前没有启用 pytest-xdist 等并行方式；日志文件、会话级浏览器和 Allure 结果目录按单进程执行设计。引入并行前应先调整这些资源的作用域和命名。
- Runner 固定使用 `reports/allure-results/` 作为结果目录，会拒绝透传覆盖 `--alluredir` 的参数。
- Python HTML 报告依赖外部 Allure CLI 和 Java；`requirements.txt` 只覆盖 Python 依赖。
- TC001 依赖 SIT 站点可访问且测试账号有效；当前只验证登录成功后的页面状态，不覆盖后续业务权限。真实凭据仅保存在被忽略的 `testdata/auth/login.json` 或环境变量中，不写入日志和版本库。
- Order002 依赖 SIT 站点中的测试订单及页面默认日期筛选结果；如果订单数据被清理或默认交易完成时间范围变化，需要同步调整 `testdata/order_query.json` 或查询条件。
- Bill001 依赖 SIT 站点中的测试应付账单及页面默认日期筛选结果；如果账单数据被清理或默认单据日期范围变化，需要同步调整 `testdata/supplier_bill_query.json` 或查询条件。
- Qfen001 依赖 SIT 站点中的清分单管理页面和导出接口可用；如果菜单名称、导出按钮或导出页面路由发生变化，需要同步调整页面对象和断言。
