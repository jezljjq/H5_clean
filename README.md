# H5_clean v2.0.01

H5_clean 是 Python + PySide6 总工程底座。当前版本已把 UI、控制器、核心状态、协议、Worker 进程和未来模块边界分开，并提供 Mock Worker 演练闭环。

## 已具备

- 版本化 JSON Lines 命令与事件协议。
- 任务状态机、线程安全事件总线、模块管理和展示状态。
- Worker 启动、stdin/stdout 通信、心跳、异常退出报告和有限等待清理。
- Mock Worker 启动、进度、暂停、恢复、停止和完成演练。
- 现有全局启动、暂停、停止按钮的控制器接线。
- 非演练模式安全拒绝执行，不会触发真实操作。
- 结构化 UI 日志，包含级别、模块和任务 ID。

## 尚未接入

真实窗口扫描、上号器、拍卖逻辑、同步器、角色信息服务、真实点击、YOLO、OCR 和大漠插件均未接入。本阶段不打包 EXE。

## 目录职责

- `ui/`: Qt 控件、布局和线程安全信号桥。
- `controllers/`: 接收 UI 意图并协调任务与模块。
- `core/`: AppState、事件总线、状态机和模块管理。
- `protocol/`: 与 UI 无关的命令、事件和 JSON 序列化。
- `services/`: Worker 进程通信边界。
- `workers/`: 独立 Worker 入口，本阶段仅有 Mock Worker。
- `models/`: 模块和日志等纯数据模型。
- `backends/`: 未来真实后端接口占位，当前不可用。
- `docs/`: 架构、接入和打包边界。

## 安装

```bash
pip install -r requirements.txt
```

## 运行

```bash
python app.py
```

在顶部将运行模式切换为“演练模式”，再点击“全局启动”即可运行 Mock 演练。其他模式会明确提示真实业务尚未接入。

## 验证

```bash
python -m unittest discover -s tests -v
python -m compileall .
```
