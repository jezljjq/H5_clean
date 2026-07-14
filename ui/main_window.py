from collections.abc import Callable
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QCloseEvent, QFontDatabase
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHeaderView,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QSplitter,
    QStyle,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from core.logger import UiLogger
from core.window_registry import WindowRegistry
from models.log_entry import LogEntry
from protocol.task_status import TaskStatus
from ui.event_bridge import UiEventBridge

if TYPE_CHECKING:
    from controllers.main_controller import MainController
    from core.app_state import AppStateSnapshot


APP_VERSION = "v2.0.01"


class MainWindow(QMainWindow):
    """Console UI that sends intent to MainController and renders AppState."""

    def __init__(self, config: dict, controller: "MainController | None" = None):
        super().__init__()
        self.config = config
        self.controller = controller
        self.window_registry = WindowRegistry()
        self.logger: UiLogger | None = None
        self._event_bridge = UiEventBridge(self)
        self._unsubscribers: list[Callable[[], None]] = []
        self._log_count = 0
        self._warning_count = 0
        self.runtime_status_labels: dict[str, QLabel] = {}

        self.setWindowTitle(f"H5 工具控制台 - UI 壳 {APP_VERSION}")
        self.resize(
            int(config.get("window_width", 1280)),
            int(config.get("window_height", 820)),
        )

        self._build_ui()
        self._apply_console_style()
        if self.controller is not None:
            self._connect_controller()
        elif self.logger is not None:
            self.logger.info(f"程序启动，当前版本：{APP_VERSION}")

    def _build_ui(self) -> None:
        root = QWidget(self)
        root.setObjectName("appRoot")
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(4, 4, 4, 4)
        root_layout.setSpacing(4)

        root_layout.addWidget(self._build_global_toolbar())

        vertical_splitter = QSplitter(Qt.Vertical, root)
        vertical_splitter.setChildrenCollapsible(False)
        vertical_splitter.addWidget(self._build_main_area())
        vertical_splitter.addWidget(self._build_log_area())
        vertical_splitter.setSizes([630, 190])
        root_layout.addWidget(vertical_splitter, 1)

        self.setCentralWidget(root)

    def _build_global_toolbar(self) -> QWidget:
        toolbar = QFrame(self)
        toolbar.setObjectName("globalToolbar")
        toolbar.setFrameShape(QFrame.StyledPanel)
        toolbar.setMinimumHeight(38)
        toolbar.setMaximumHeight(42)
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(6, 4, 6, 4)
        layout.setSpacing(4)

        self.scan_button = self._button(
            "扫描窗口",
            QStyle.SP_BrowserReload,
            role="primary",
            handler=self._on_scan,
        )
        self.global_start_button = self._button(
            "全局启动",
            QStyle.SP_MediaPlay,
            role="start",
            handler=self._on_global_start,
        )
        self.global_pause_button = self._button(
            "全局暂停",
            QStyle.SP_MediaPause,
            role="pause",
            handler=self._on_global_pause_resume,
        )
        self.global_stop_button = self._button(
            "全局停止",
            QStyle.SP_MediaStop,
            role="stop",
            handler=self._on_global_stop,
        )
        layout.addWidget(self.scan_button)
        layout.addWidget(self.global_start_button)
        layout.addWidget(self.global_pause_button)
        layout.addWidget(self.global_stop_button)
        layout.addWidget(self._vertical_separator())

        mode_label = QLabel("运行模式")
        mode_label.setObjectName("toolbarLabel")
        layout.addWidget(mode_label)

        self.run_mode_combo = QComboBox()
        self.run_mode_combo.addItems(self.config.get("available_run_modes", []))
        current_mode = self.config.get("run_mode", "")
        if current_mode:
            self.run_mode_combo.setCurrentText(current_mode)
        self.run_mode_combo.setMinimumWidth(130)
        layout.addWidget(self.run_mode_combo)
        layout.addStretch(1)

        status_frame = QFrame(toolbar)
        status_frame.setObjectName("globalStatus")
        status_layout = QHBoxLayout(status_frame)
        status_layout.setContentsMargins(8, 3, 8, 3)
        self.status_label = QLabel(
            "模块：mock | 任务：Idle | 进度：0% | Worker：stopped"
        )
        self.status_label.setObjectName("globalStatusText")
        self.status_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        status_layout.addWidget(self.status_label)
        layout.addWidget(status_frame)

        return toolbar

    def _build_main_area(self) -> QWidget:
        splitter = QSplitter(Qt.Horizontal, self)
        splitter.setChildrenCollapsible(False)
        splitter.addWidget(self._build_window_manager())
        splitter.addWidget(self._build_feature_config())
        splitter.addWidget(self._build_realtime_monitor())
        splitter.setSizes([355, 575, 310])
        return splitter

    def _build_window_manager(self) -> QWidget:
        group = QGroupBox("窗口管理")
        layout = QVBoxLayout(group)
        layout.setContentsMargins(6, 7, 6, 6)
        layout.setSpacing(4)

        select_layout = QHBoxLayout()
        select_layout.addWidget(self._button("一键全选"))
        select_layout.addWidget(self._button("清空全选"))
        select_layout.addStretch(1)
        self.window_summary = QLabel("已扫描：0  |  已选择：0")
        self.window_summary.setObjectName("mutedText")
        select_layout.addWidget(self.window_summary)
        layout.addLayout(select_layout)

        self.window_table = QTableWidget(0, 5, group)
        self.window_table.setHorizontalHeaderLabels(
            ["选择", "窗口标题", "hwnd", "拍卖页", "滚动页"]
        )
        self.window_table.verticalHeader().setVisible(False)
        self.window_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.window_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.window_table.setAlternatingRowColors(True)
        header = self.window_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.Fixed)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.Fixed)
        header.setSectionResizeMode(3, QHeaderView.Fixed)
        header.setSectionResizeMode(4, QHeaderView.Fixed)
        self.window_table.setColumnWidth(0, 44)
        self.window_table.setColumnWidth(2, 76)
        self.window_table.setColumnWidth(3, 58)
        self.window_table.setColumnWidth(4, 58)
        self.window_table.setMinimumHeight(220)
        layout.addWidget(self.window_table, 1)

        action_grid = QGridLayout()
        action_grid.setHorizontalSpacing(4)
        action_grid.setVerticalSpacing(4)
        action_grid.addWidget(self._button("启动窗口任务", role="start"), 0, 0)
        action_grid.addWidget(self._button("暂停窗口任务", role="pause"), 0, 1)
        action_grid.addWidget(self._button("停止窗口任务", role="stop"), 1, 0)
        action_grid.addWidget(self._button("重置窗口任务"), 1, 1)
        layout.addLayout(action_grid)

        return group

    def _build_feature_config(self) -> QWidget:
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        layout.addWidget(self._build_task_orchestration_group())
        layout.addWidget(self._build_auction_config_group())
        layout.addWidget(self._build_syncer_config_group())
        layout.addStretch(1)

        scroll.setWidget(container)
        return scroll

    def _build_task_orchestration_group(self) -> QWidget:
        group = QGroupBox("任务编排")
        layout = QVBoxLayout(group)
        layout.setContentsMargins(6, 8, 6, 6)
        layout.setSpacing(4)

        form = QFormLayout()
        self._configure_form(form)
        self.task_plan_name = QLineEdit()
        self.task_plan_name.setPlaceholderText("任务方案")
        self.task_interval = QSpinBox()
        self.task_interval.setRange(0, 999999)
        self.task_interval.setSuffix(" ms")
        form.addRow("任务方案", self.task_plan_name)
        form.addRow("执行间隔", self.task_interval)
        layout.addLayout(form)

        buttons = QHBoxLayout()
        buttons.addWidget(self._button("加载任务方案"))
        buttons.addWidget(self._button("保存任务方案"))
        buttons.addWidget(self._button("编排预检"))
        buttons.addStretch(1)
        layout.addLayout(buttons)
        return group

    def _build_auction_config_group(self) -> QWidget:
        group = QGroupBox("中枢拍卖配置")
        layout = QVBoxLayout(group)
        layout.setContentsMargins(6, 8, 6, 6)
        layout.setSpacing(4)

        form = QFormLayout()
        self._configure_form(form)
        self.auction_profile = QLineEdit()
        self.auction_profile.setPlaceholderText("配置名称")
        self.auction_timeout = QSpinBox()
        self.auction_timeout.setRange(0, 999999)
        self.auction_timeout.setSuffix(" ms")
        self.auction_strategy = QComboBox()
        self.auction_strategy.addItems(["策略 A", "策略 B", "策略 C"])
        form.addRow("配置名称", self.auction_profile)
        form.addRow("超时时间", self.auction_timeout)
        form.addRow("策略模板", self.auction_strategy)
        layout.addLayout(form)

        buttons = QHBoxLayout()
        buttons.addWidget(self._button("保存拍卖配置"))
        buttons.addWidget(self._button("拍卖配置预检"))
        buttons.addWidget(self._button("重置拍卖配置"))
        buttons.addStretch(1)
        layout.addLayout(buttons)
        return group

    def _build_syncer_config_group(self) -> QWidget:
        group = QGroupBox("同步器配置")
        layout = QVBoxLayout(group)
        layout.setContentsMargins(6, 8, 6, 6)
        layout.setSpacing(4)

        form = QFormLayout()
        self._configure_form(form)
        self.sync_profile = QComboBox()
        self.sync_profile.addItems(["同步方案 A", "同步方案 B"])
        self.sync_delay = QSpinBox()
        self.sync_delay.setRange(0, 999999)
        self.sync_delay.setSuffix(" ms")
        self.sync_tolerance = QDoubleSpinBox()
        self.sync_tolerance.setRange(0.0, 100.0)
        self.sync_tolerance.setSingleStep(0.1)
        self.sync_tolerance.setSuffix(" %")
        form.addRow("同步方案", self.sync_profile)
        form.addRow("同步延迟", self.sync_delay)
        form.addRow("容差范围", self.sync_tolerance)
        layout.addLayout(form)

        buttons = QHBoxLayout()
        buttons.addWidget(self._button("保存同步器配置"))
        buttons.addWidget(self._button("同步器预检"))
        buttons.addWidget(self._button("重置同步器配置"))
        buttons.addStretch(1)
        layout.addLayout(buttons)
        return group

    def _build_realtime_monitor(self) -> QWidget:
        group = QGroupBox("实时监控")
        layout = QVBoxLayout(group)
        layout.setContentsMargins(6, 7, 6, 6)
        layout.setSpacing(5)

        layout.addWidget(self._build_runtime_status_group())
        layout.addWidget(self._build_auto_window_config_group())
        layout.addWidget(self._build_auction_window_config_group())
        layout.addWidget(self._build_scanned_window_group())
        layout.addStretch(1)
        return group

    def _build_runtime_status_group(self) -> QWidget:
        group = QGroupBox("运行状态")
        grid = QGridLayout(group)
        grid.setContentsMargins(6, 8, 6, 6)
        grid.setHorizontalSpacing(5)
        grid.setVerticalSpacing(4)

        status_items = [
            ("任务", "空闲", "idle"),
            ("同步", "关闭", "off"),
            ("拍卖", "关闭", "off"),
            ("窗口", "0", "idle"),
        ]
        for index, (name, value, state) in enumerate(status_items):
            row = index // 2
            column = (index % 2) * 2
            key_label = QLabel(name)
            key_label.setObjectName("statusKey")
            value_label = QLabel(value)
            value_label.setProperty("state", state)
            value_label.setAlignment(Qt.AlignCenter)
            self.runtime_status_labels[name] = value_label
            grid.addWidget(key_label, row, column)
            grid.addWidget(value_label, row, column + 1)

        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(3, 1)
        return group

    def _build_auto_window_config_group(self) -> QWidget:
        group = QGroupBox("自动化任务窗口配置")
        form = QFormLayout(group)
        self._configure_form(form)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        form.addRow("宽度", self._spin_from_layout("window_width", 100, 9999, " px"))
        form.addRow("高度", self._spin_from_layout("window_height", 100, 9999, " px"))
        form.addRow("窗口数量", self._spin_from_layout("window_count", 0, 999, ""))
        form.addRow("每行数量", self._spin_from_layout("windows_per_row", 1, 99, ""))
        form.addRow("动态缩放识别", self._checkbox_from_layout("dynamic_scale_detection"))
        return group

    def _build_auction_window_config_group(self) -> QWidget:
        group = QGroupBox("中枢拍卖窗口配置")
        form = QFormLayout(group)
        self._configure_form(form)
        self.auction_window_title = QLineEdit()
        self.auction_window_title.setPlaceholderText("窗口标题")
        self.speed_multiplier = QDoubleSpinBox()
        self.speed_multiplier.setRange(0.1, 20.0)
        self.speed_multiplier.setSingleStep(0.1)
        self.speed_multiplier.setValue(
            float(self.config.get("layout", {}).get("speed_multiplier", 1.0))
        )
        self.speed_multiplier.setSuffix(" x")
        form.addRow("窗口标题", self.auction_window_title)
        form.addRow("变速倍数", self.speed_multiplier)
        form.addRow("整理窗口", self._button("整理窗口"))
        return group

    def _build_scanned_window_group(self) -> QWidget:
        group = QGroupBox("已扫描窗口整理")
        layout = QVBoxLayout(group)
        self.scanned_summary = QLabel("已扫描窗口数量：0")
        self.scanned_summary.setObjectName("monitorValue")
        self.scanned_summary.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        layout.addWidget(self.scanned_summary)
        layout.addWidget(self._button("刷新扫描整理"))
        return group

    def _build_log_area(self) -> QWidget:
        group = QGroupBox("运行日志与告警")
        layout = QVBoxLayout(group)
        layout.setContentsMargins(6, 7, 6, 6)
        layout.setSpacing(4)

        controls = QHBoxLayout()
        controls.addWidget(QLabel("窗口过滤"))
        self.log_filter_combo = QComboBox()
        self.log_filter_combo.addItems(["全部窗口"])
        self.log_filter_combo.setMinimumWidth(150)
        controls.addWidget(self.log_filter_combo)
        self.log_summary = QLabel("日志：0  |  告警：0")
        self.log_summary.setObjectName("mutedText")
        controls.addWidget(self.log_summary)
        controls.addStretch(1)
        controls.addWidget(self._button("清空日志", QStyle.SP_DialogResetButton))
        controls.addWidget(self._button("复制日志", QStyle.SP_FileDialogDetailedView))
        controls.addWidget(self._button("导出日志", QStyle.SP_DialogSaveButton))
        layout.addLayout(controls)

        self.log_text = QPlainTextEdit(group)
        self.log_text.setReadOnly(True)
        self.log_text.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.log_text.setMinimumHeight(130)
        fixed_font = QFontDatabase.systemFont(QFontDatabase.FixedFont)
        fixed_font.setPointSize(9)
        self.log_text.setFont(fixed_font)
        layout.addWidget(self.log_text, 1)
        self.logger = UiLogger(self.log_text)

        return group

    def _button(
        self,
        text: str,
        standard_icon: QStyle.StandardPixmap | None = None,
        role: str = "default",
        handler: Callable[[], None] | None = None,
    ) -> QPushButton:
        button = QPushButton(text)
        button.setProperty("role", role)
        if standard_icon is not None:
            button.setIcon(self.style().standardIcon(standard_icon))
        button.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        if handler is None:
            button.clicked.connect(
                lambda checked=False, label=text: self._handle_unavailable(label)
            )
        else:
            button.clicked.connect(lambda checked=False: handler())
        return button

    def _vertical_separator(self) -> QFrame:
        separator = QFrame(self)
        separator.setFrameShape(QFrame.VLine)
        separator.setFrameShadow(QFrame.Sunken)
        return separator

    def _configure_form(self, form: QFormLayout) -> None:
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        form.setHorizontalSpacing(8)
        form.setVerticalSpacing(5)

    def _spin_from_layout(
        self, key: str, minimum: int, maximum: int, suffix: str
    ) -> QSpinBox:
        spin = QSpinBox()
        spin.setRange(minimum, maximum)
        spin.setValue(int(self.config.get("layout", {}).get(key, minimum)))
        if suffix:
            spin.setSuffix(suffix)
        return spin

    def _checkbox_from_layout(self, key: str) -> QCheckBox:
        checkbox = QCheckBox("启用")
        checkbox.setChecked(bool(self.config.get("layout", {}).get(key, False)))
        return checkbox

    def _connect_controller(self) -> None:
        self._event_bridge.state_received.connect(self._apply_state)
        self._event_bridge.log_received.connect(self._append_log_entry)
        self._unsubscribers.append(
            self.controller.subscribe_state(self._event_bridge.state_received.emit)
        )
        self._unsubscribers.append(
            self.controller.subscribe_log(self._event_bridge.log_received.emit)
        )
        self._apply_state(self.controller.snapshot())
        self.controller.announce_startup(APP_VERSION)

    @Slot(object)
    def _apply_state(self, state: "AppStateSnapshot") -> None:
        self.status_label.setText(
            f"模块：{state.module_id} | 任务：{state.task_status.value} | "
            f"进度：{state.progress}% | Worker：{state.worker_health.value}"
        )
        task_label = self.runtime_status_labels.get("任务")
        if task_label is not None:
            task_label.setText(state.task_status.value)
            self._set_state_property(task_label, self._task_style(state.task_status))
        self.global_pause_button.setText(
            "全局恢复" if state.task_status is TaskStatus.PAUSED else "全局暂停"
        )

    @Slot(object)
    def _append_log_entry(self, entry: LogEntry) -> None:
        if self.logger is None:
            return
        self.logger.write(entry)
        self._log_count += 1
        if entry.level in {"WARNING", "ERROR", "CRITICAL"}:
            self._warning_count += 1
        self.log_summary.setText(
            f"日志：{self._log_count}  |  告警：{self._warning_count}"
        )

    def _on_scan(self) -> None:
        self._handle_unavailable("扫描窗口")

    def _on_global_start(self) -> None:
        if self.controller is None:
            self._log_message("点击了全局启动")
            return
        self.controller.start_global(self.run_mode_combo.currentText())

    def _on_global_pause_resume(self) -> None:
        if self.controller is None:
            self._log_message(f"点击了{self.global_pause_button.text()}")
            return
        self.controller.pause_or_resume_global()

    def _on_global_stop(self) -> None:
        if self.controller is None:
            self._log_message("点击了全局停止")
            return
        self.controller.stop_global()

    def _handle_unavailable(self, label: str) -> None:
        if self.controller is None:
            self._log_message(f"点击了{label}")
            return
        self.controller.unavailable_action(label)

    def _log_message(self, action: str) -> None:
        if self.logger is not None:
            self.logger.info(f"{action}，当前仅记录日志，功能未接入")

    @staticmethod
    def _task_style(status: TaskStatus) -> str:
        if status in {TaskStatus.STARTING, TaskStatus.RUNNING, TaskStatus.STOPPING}:
            return "active"
        if status is TaskStatus.PAUSED:
            return "paused"
        if status is TaskStatus.FAILED:
            return "failed"
        if status in {TaskStatus.COMPLETED, TaskStatus.CANCELLED}:
            return "done"
        return "idle"

    @staticmethod
    def _set_state_property(label: QLabel, state: str) -> None:
        label.setProperty("state", state)
        label.style().unpolish(label)
        label.style().polish(label)

    def closeEvent(self, event: QCloseEvent) -> None:
        if self.controller is not None:
            self.controller.shutdown()
        for unsubscribe in self._unsubscribers:
            unsubscribe()
        self._unsubscribers.clear()
        event.accept()

    def _apply_console_style(self) -> None:
        self.setStyleSheet(
            """
            QWidget#appRoot {
                background: #dfe2e5;
            }
            QWidget {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
                font-size: 11px;
            }
            QFrame#globalToolbar {
                background: #343a40;
                border: 1px solid #20252a;
            }
            QFrame#globalStatus {
                background: #20252a;
                border: 1px solid #747c84;
            }
            QLabel#toolbarLabel {
                color: #f3f4f5;
                font-weight: 600;
            }
            QLabel#globalStatusText {
                color: #f1f3f5;
            }
            QLabel#mutedText {
                color: #626970;
            }
            QLabel#monitorValue {
                background: #ffffff;
                border: 1px solid #b6bbc0;
                padding: 4px 6px;
            }
            QLabel#statusKey {
                color: #565d64;
                background: #e6e8ea;
                border: 1px solid #c0c4c8;
                padding: 3px 5px;
            }
            QLabel[state="idle"] {
                color: #176b38;
                background: #edf6ef;
                border: 1px solid #91b99b;
                font-weight: 600;
                padding: 3px 5px;
            }
            QLabel[state="off"] {
                color: #5f666d;
                background: #f0f1f2;
                border: 1px solid #b7bcc1;
                font-weight: 600;
                padding: 3px 5px;
            }
            QLabel[state="active"] {
                color: #145a86;
                background: #e7f2fa;
                border: 1px solid #79a8c8;
                font-weight: 600;
                padding: 3px 5px;
            }
            QLabel[state="paused"] {
                color: #7a5500;
                background: #fff3d7;
                border: 1px solid #c6a45d;
                font-weight: 600;
                padding: 3px 5px;
            }
            QLabel[state="failed"] {
                color: #8a2525;
                background: #fbe8e8;
                border: 1px solid #c47e7e;
                font-weight: 600;
                padding: 3px 5px;
            }
            QLabel[state="done"] {
                color: #3f484f;
                background: #e9ebed;
                border: 1px solid #a8adb2;
                font-weight: 600;
                padding: 3px 5px;
            }
            QGroupBox {
                background: #f3f4f5;
                border: 1px solid #7f878e;
                margin-top: 8px;
                padding: 4px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 7px;
                color: #30363b;
                font-weight: 600;
                padding: 0 4px;
            }
            QPushButton {
                min-height: 22px;
                padding: 1px 7px;
                border: 1px solid #9da2a7;
                background: #f5f5f5;
            }
            QPushButton:hover {
                background: #ffffff;
                border-color: #5d6770;
            }
            QPushButton:pressed {
                background: #d9dde1;
            }
            QPushButton[role="primary"] {
                background: #e7f0f8;
                border-color: #6d8ca8;
            }
            QPushButton[role="start"] {
                background: #e5f2e8;
                border-color: #6f9877;
            }
            QPushButton[role="pause"] {
                background: #fff2d8;
                border-color: #b18a45;
            }
            QPushButton[role="stop"] {
                background: #f8e3e3;
                border-color: #a86d6d;
            }
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
                min-height: 20px;
                background: #ffffff;
                border: 1px solid #a9aeb3;
            }
            QTableWidget {
                gridline-color: #b8b8b8;
                background: #ffffff;
                alternate-background-color: #f3f5f7;
                selection-background-color: #d9e8f5;
                selection-color: #111111;
            }
            QHeaderView::section {
                color: #ffffff;
                background: #59626b;
                border: 0;
                border-right: 1px solid #78818a;
                border-bottom: 1px solid #373d42;
                padding: 3px;
            }
            QPlainTextEdit {
                background: #ffffff;
                border: 1px solid #a4a9ae;
            }
            QSplitter::handle {
                background: #c5c9cd;
            }
            """
        )
