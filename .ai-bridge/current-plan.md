# H5_clean v2.0 总工程底座第一阶段

Updated: 2026-07-13T17:40:06.840Z
Workspace: D:\Ai\codex\H5_clean
Target agent: Codex (codex)

## Plan

# H5_clean v2.0 总工程底座第一阶段开发计划

## 一、项目与目标

- 主开发目录：`D:\Ai\codex\H5_clean`
- 当前状态：PySide6 UI 壳 v1.1，所有业务按钮只写日志；窗口、上号器、同步器、角色服务、识图均未真实接入。
- 本轮目标版本：`v2.0`
- 本轮目标不是迁移任何完整子项目，而是把 H5_clean 升级为可长期承载独立 Core / Worker / HTTP API 的总工程底座。
- UI 后续还会继续修改，因此本轮必须把 UI、控制器、任务状态、模块调用和 Worker 通信解耦；不按当前 UI 像素结构写死业务逻辑。

## 二、必须继承的既定路线

1. `H5_clean` 是后续唯一主开发入口，继续使用 Python + PySide6。
2. 不把以下独立项目整体复制进 H5_clean：
   - `D:\Ai\codex\上号器`
   - `D:\Ai\codex\同步器`
   - `D:\Ai\codex\H5_RoleInfo_Service`
   - `D:\Ai\codex\H5_YOLO_Capture`
3. 后续接入方式固定为：
   - 上号器：稳定核心的无界面 Worker / CLI 适配。
   - 同步器：轻量 SyncerWorker 引用 `WindowSyncer.Core.dll`，不携带原 WPF App。
   - 角色信息服务：本机 HTTP API 客户端，不合并源码。
   - YOLO：只带推理 Worker、最终模型和规则配置，不带采集器、训练集、runs 或标注工具。
4. 可参考旧 `D:\Ai\codex\H5` 中已经验证过的 Worker 协议、状态机、心跳和异常退出设计，但不得复制旧 WPF UI，也不得整包复制旧 H5 工程。
5. 本轮不接真实窗口扫描、不接大漠、不接 OCR、不接 YOLO、不接真实点击、不接真实上号、不接同步器、不接角色服务。
6. 本轮不打包 EXE。
7. 不新增重量级依赖，优先只使用 Python 标准库 + 当前 PySide6。

## 三、项目启动与版本控制

1. 先阅读：
   - `.ai-bridge/pro-context.md`
   - `README.md`
   - `CHANGELOG.md`
   - `app.py`
   - `ui/main_window.py`
   - `core/*.py`
   - `backends/*.py`
   - `tests/*.py`
2. 本项目已有远程仓库：`https://github.com/jezljjq/H5_clean.git`。当前本地目录缺少 `.git` 元数据，但不得将其当作全新、无远程历史的仓库处理。
3. 先执行只读核对：
   - `git ls-remote https://github.com/jezljjq/H5_clean.git`
   - 确认远程默认分支和是否可访问；若仓库为私有，以本机已配置的 GitHub 凭据为准。
4. Git 恢复必须非破坏性：
   - 不删除、覆盖或移动当前 `D:\Ai\codex\H5_clean` 中的任何现有源码。
   - 不直接执行 `git reset --hard`、`git clean -fd`、强制 checkout 或任何可能覆盖当前文件的命令。
   - 优先将远程仓库克隆到同级临时目录进行内容与历史比对，再决定如何恢复当前目录的 `.git` 关联。
   - 若采用在当前目录执行 `git init` + `git remote add origin` + `git fetch` 的方式，只能把它作为恢复远程历史元数据的技术手段；在未完成差异比对前不得 checkout、reset 或提交。
   - 把远程基线、当前本地差异和最终采用的恢复方式写入 `.ai-bridge/agent-status.md`。
   - 不自动提交、不推送。
5. 按项目规则在开始阶段尝试执行 `code-review-graph build`。若本机命令不可用，记录到状态文档，不因此阻塞开发，也不要自行安装未知工具。
6. 创建 `AGENTS.md`，写明本计划中的长期边界、禁止整包迁移、UI/业务分层、版本管理、危险操作和验证要求。
7. 版本从 v1.1 升级为 v2.0；主窗口标题和启动日志同步显示 v2.0。不要大改当前 UI 风格和区域布局，不把当前 UI 当最终定稿。

## 四、本轮架构落地

### 4.1 新增目录

在不破坏现有项目的前提下建立：

```text
controllers/
models/
protocol/
workers/
services/
docs/
```

可以保留现有 `core/`、`backends/`、`modules/`、`ui/`，但职责需要清晰。

### 4.2 协议层 `protocol/`

实现可测试、与 UI 无关的 JSON Lines 协议模型：

- `protocol_version.py`
- `commands.py`
- `events.py`
- `task_status.py`
- `error_codes.py`
- `serialization.py`

至少定义：

命令：
- `Ping`
- `GetStatus`
- `StartTask`
- `PauseTask`
- `ResumeTask`
- `StopTask`
- `Shutdown`

事件：
- `Ack`
- `Log`
- `Progress`
- `Status`
- `Heartbeat`
- `Completed`
- `Failed`
- `Cancelled`

任务状态：
- `Idle`
- `Queued`
- `Starting`
- `Running`
- `Paused`
- `Stopping`
- `Completed`
- `Failed`
- `Cancelled`

协议对象至少包含：
- protocol_version
- command_id / event_id
- task_id
- module_id
- timestamp
- payload
- error_code / error_message（事件需要时）

要求：
- JSON 序列化和反序列化稳定。
- 未知字段可安全忽略或给出明确协议错误。
- 不在协议层依赖 PySide6。
- 不保存真实密码、Cookie、Token 等敏感字段。

### 4.3 核心层 `core/`

新增或完善：

- `app_state.py`：全局只保存可展示状态，不承载具体 UI 控件。
- `event_bus.py`：线程安全的订阅/发布机制，业务层不直接操作具体控件。
- `task_manager.py`：维护任务状态机和合法转换；非法转换必须拒绝并写明原因。
- `module_manager.py`：注册模块、能力、启用状态、运行方式和健康状态。
- `worker_client.py` 或放入 `services/`：负责启动 Worker、stdin/stdout JSON Lines、事件读取、停止和进程清理。

状态机至少支持：
- Idle → Queued → Starting → Running
- Running ↔ Paused
- Running / Paused → Stopping → Cancelled
- Running → Completed / Failed

不得通过 UI 文案推测任务成功；只根据 Worker 事件更新状态。

### 4.4 模块模型与配置

新增模块定义模型，例如：

- module_id
- display_name
- execution_mode：`in_process` / `worker` / `http`
- enabled
- entrypoint
- capabilities
- health_status

新增 `configs/modules.json` 或等效配置：

- `mock`：本轮启用。
- `launcher`、`syncer`、`role_service`、`vision`：仅声明未来能力，默认禁用，不配置写死的绝对业务路径。

配置路径必须支持项目相对路径；不得把用户电脑上的其他项目目录写进正式默认配置。

### 4.5 Mock Worker 闭环

实现一个轻量 `workers/mock_worker.py`：

- 使用当前 Python 解释器启动。
- stdin 逐行接收 JSON 命令，stdout 逐行输出 JSON 事件。
- 支持 Ping、GetStatus、StartTask、PauseTask、ResumeTask、StopTask、Shutdown。
- StartTask 只执行演练任务：阶段进度、日志、心跳、完成。
- 暂停后进度停止，恢复后继续。
- 停止后返回 Cancelled，不伪装 Completed。
- 异常命令返回 Failed 或明确协议错误，但 Worker 不应无故退出。
- Worker 正常 Shutdown 后退出；主程序关闭时清理本程序启动的 Worker。
- 不用 shell=True，不拼接不可信命令字符串。

### 4.6 控制器层 `controllers/`

建立最小控制器，例如：

- `main_controller.py`
- `task_controller.py`

职责：
- UI 发出用户意图。
- 控制器调用 TaskManager / ModuleManager / WorkerClient。
- Worker 事件通过事件总线回到控制器。
- 控制器更新 AppState，再由 UI 刷新。

禁止：
- WorkerClient 直接访问 QLabel、QTableWidget、QPlainTextEdit。
- `main_window.py` 直接管理 subprocess、线程和 JSON 协议。

## 五、现有 UI 的最小接线

不大改当前布局，只做必要接线：

1. `全局启动`：
   - 只有运行模式为“演练模式”时才启动 Mock Worker 演练任务。
   - 其他模式明确提示“真实业务尚未接入，本次未执行”，绝不触发真实操作。
2. `全局暂停`：运行中暂停；暂停状态下可以恢复。若当前按钮文案不适合双态，可由控制器保持逻辑，避免大幅改 UI。
3. `全局停止`：停止当前 Mock 任务并最终进入 Cancelled。
4. 顶部状态文本由 AppState 驱动，至少显示模块、任务状态和进度，不再写死 `账号：test`。
5. 底部日志继续使用现有日志控件，但日志来源改为事件总线；保留时间、级别、模块、任务 ID。
6. `扫描窗口`、上号器、拍卖、同步器等尚未接入的按钮继续安全提示“功能未接入”，不能伪造扫描结果或成功状态。
7. 保留现有 UI 可启动、可拖动分隔条、当前配置控件，不做视觉重构。

## 六、线程与退出安全

1. UI 线程不得阻塞读取 Worker stdout。
2. 使用后台线程或 Qt 线程安全桥接读取事件。
3. 所有后台线程必须能结束，测试中不得残留非守护进程。
4. 主窗口关闭时：
   - 停止当前任务；
   - 发送 Shutdown；
   - 有限等待；
   - 仅清理本程序启动的 Worker；
   - 不扫描或杀死其他无关 Python / EXE 进程。
5. Worker 崩溃时将任务标记 Failed，并输出实际错误；本轮不做自动无限重启。

## 七、测试与验证

保留现有 8 个测试并修正为符合 v2.0 的真实断言，新增测试至少覆盖：

1. 命令/事件 JSON 往返。
2. 未知协议版本或无效消息的错误处理。
3. TaskManager 合法状态转换。
4. TaskManager 非法状态转换拒绝。
5. ModuleManager 模块注册、禁用和健康状态。
6. Mock Worker Ping。
7. Mock Worker Start → Progress → Completed。
8. Mock Worker Pause → Resume。
9. Mock Worker Stop → Cancelled。
10. Worker 异常退出 → Task Failed。
11. UI 演练模式启动后状态和日志更新。
12. 非演练模式点击全局启动不执行 Worker。
13. 关闭窗口后无残留 Worker。
14. 配置缺失时使用安全默认值。

最终必须执行并记录：

```text
python -m unittest discover -s tests -v
python -m compileall .
```

可增加一个不依赖显示器的 offscreen UI 冒烟测试。不得为了测试通过而把真实错误吞掉。

## 八、文档

新增：

- `docs/ARCHITECTURE.md`：H5_clean 分层与数据流。
- `docs/MODULE_INTEGRATION.md`：上号器 / 同步器 / 角色服务 / Vision 的未来接入边界。
- `docs/PACKAGING_BOUNDARY.md`：正式包允许和禁止包含的内容，重点防止重复 Python、Qt、训练数据和独立 UI。
- `docs/PHASE1_ACCEPTANCE.md`：本轮验收清单。

更新：

- `README.md`：准确说明 v2.0 当前已具备“总工程底座 + Mock Worker”，仍未接真实业务。
- `CHANGELOG.md`：写明 v2.0 结构升级。
- `.ai-bridge/agent-status.md`：严格区分已完成、已开发但未验证、未完成、当前阻塞、下一步。
- `.ai-bridge/implementation-diff.patch` 和执行日志。

## 九、禁止事项

1. 不整包复制任何兄弟项目。
2. 不修改兄弟项目源码。
3. 不把旧 `D:\Ai\codex\H5` WPF UI 迁过来。
4. 不接入真实账号或真实凭据。
5. 不接 YOLO / OCR / 大漠 / OpenCV / Playwright。
6. 不打包 EXE。
7. 不删除原 UI 或已有测试。
8. 不做与本轮无关的 UI 美化。
9. 不写死窗口数量、分辨率、坐标、标题、进程名、账号映射或其他业务路径。
10. 不自动提交、推送或覆盖用户现有文件。

## 十、本轮完成标准

只有同时满足以下条件才算完成：

- H5_clean 成为独立可追踪的工程目录。
- v2.0 标题、日志、README、CHANGELOG 一致。
- 协议层、任务状态机、模块管理、事件总线、WorkerClient 和 Mock Worker 均已实现。
- 现有 UI 在不大改布局的情况下完成 Mock 演练闭环。
- 非演练模式不会误执行。
- 退出无残留 Worker。
- 全部自动化测试和 compileall 通过。
- 文档清楚说明未来接入边界和打包控制。
- 状态文档准确，不把 Mock 验证描述成真实业务完成。

完成后停止，不继续接真实窗口中心；下一阶段由 ChatGPT 审查后再下发。

## Implementation contract

- Work from this plan in small, reviewable steps.
- Keep edits scoped to the requested task and existing project conventions.
- Run focused verification before handing work back.
- Update .ai-bridge/agent-status.md with files touched, checks run, results, blockers, and review notes.
- Save the final review diff to .ai-bridge/implementation-diff.patch when practical.
- Append notable execution events to .ai-bridge/execution-log.jsonl when the implementation agent supports logging.
