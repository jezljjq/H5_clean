# H5_clean 主工程第一阶段开发上下文

Generated: 2026-07-13T17:38:58.740Z
Workspace: D:\Ai\codex\H5_clean
Workspace ID: ws_a5d9d1b55cce7855c309a06d
Write mode: workspace
Bash mode: full
Tool mode: standard

Purpose: paste this bundle into a high-context ChatGPT model when that model cannot call the CodexPro MCP tools directly.
Instruction for ChatGPT: use this as repository context, produce a narrow Codex execution plan, and avoid inventing files or runtime facts not shown here.

## Repository Tree

.
├── __pycache__/
│   └── app.cpython-314.pyc
├── backends/
│   ├── __pycache__/
│   │   ├── __init__.cpython-314.pyc
│   │   ├── capture_backend.cpython-314.pyc
│   │   └── click_backend.cpython-314.pyc
│   ├── __init__.py
│   ├── capture_backend.py
│   └── click_backend.py
├── configs/
│   └── app_config.json
├── core/
│   ├── __pycache__/
│   │   ├── __init__.cpython-314.pyc
│   │   ├── config_manager.cpython-314.pyc
│   │   ├── logger.cpython-314.pyc
│   │   └── window_registry.cpython-314.pyc
│   ├── __init__.py
│   ├── config_manager.py
│   ├── logger.py
│   └── window_registry.py
├── logs/
├── modules/
│   ├── __pycache__/
│   │   └── __init__.cpython-314.pyc
│   ├── auction/
│   │   ├── __pycache__/
│   │   │   └── __init__.cpython-314.pyc
│   │   └── __init__.py
│   ├── launcher/
│   │   ├── __pycache__/
│   │   │   └── __init__.cpython-314.pyc
│   │   └── __init__.py
│   ├── syncer/
│   │   ├── __pycache__/
│   │   │   └── __init__.cpython-314.pyc
│   │   └── __init__.py
│   ├── window_manager/
│   │   ├── __pycache__/
│   │   │   └── __init__.cpython-314.pyc
│   │   └── __init__.py
│   └── __init__.py
├── tests/
│   ├── __pycache__/
│   │   ├── test_core_placeholders.cpython-314.pyc
│   │   └── test_main_window_v11.cpython-314.pyc
│   ├── test_core_placeholders.py
│   └── test_main_window_v11.py
├── ui/
│   ├── __pycache__/
│   │   ├── __init__.cpython-314.pyc
│   │   └── main_window.cpython-314.pyc
│   ├── widgets/
│   │   ├── __pycache__/
│   │   │   └── __init__.cpython-314.pyc
│   │   └── __init__.py
│   ├── __init__.py
│   └── main_window.py
├── app.py
├── CHANGELOG.md
├── README.md
├── requirements.txt
├── ui_before_v1101.png
├── ui_v1.1.01.png
└── ui_v1.1.02.png

## Git Status

```text
fatal: not a git repository (or any of the parent directories): .git
```

## Recent Commits

```text
fatal: not a git repository (or any of the parent directories): .git
```

## Git Diff

```diff
warning: Not a git repository. Use --no-index to compare two paths outside a working tree
usage: git diff --no-index [<options>] <path> <path> [<pathspec>...]

Diff output format options
    -p, --patch           generate patch
    -s, --no-patch        suppress diff output
    -u                    generate patch
    -U, --unified[=<n>]   generate diffs with <n> lines context
    -W, --[no-]function-context
                          generate diffs with <n> lines context
    --raw                 generate the diff in raw format
    --patch-with-raw      synonym for '-p --raw'
    --patch-with-stat     synonym for '-p --stat'
    --numstat             machine friendly --stat
    --shortstat           output only the last line of --stat
    -X, --dirstat[=<param1>,<param2>...]
                          output the distribution of relative amount of changes for each sub-directory
    --cumulative          synonym for --dirstat=cumulative
    --dirstat-by-file[=<param1>,<param2>...]
                          synonym for --dirstat=files,<param1>,<param2>...
    --check               warn if changes introduce conflict markers or whitespace errors
    --summary             condensed summary such as creations, renames and mode changes
    --name-only           show only names of changed files
    --name-status         show only names and status of changed files
    --stat[=<width>[,<name-width>[,<count>]]]
                          generate diffstat
    --stat-width <width>  generate diffstat with a given width
    --stat-name-width <width>
                          generate diffstat with a given name width
    --stat-graph-width <width>
                          generate diffstat with a given graph width
    --stat-count <count>  generate diffstat with limited lines
    --[no-]compact-summary
                          generate compact summary in diffstat
    --binary              output a binary diff that can be applied
    --[no-]full-index     show full pre- and post-image object names on the "index" lines
    --[no-]color[=<when>] show colored diff
    --ws-error-highlight <kind>
                          highlight whitespace errors in the 'context', 'old' or 'new' lines in the diff
    -z                    do not munge pathnames and use NULs as output field terminators in --raw or --numstat
    --[no-]abbrev[=<n>]   use <n> digits to display object names
    --src-prefix <prefix> show the given source prefix instead of "a/"
    --dst-prefix <prefix> show the given destination prefix instead of "b/"
    --line-prefix <prefix>
                          prepend an additional prefix to every line of output
    --no-prefix           do not show any source or destination prefix
    --default-prefix      use default prefixes a/ and b/
    --inter-hunk-context <n>
                          show context between diff hunks up to the specified number of lines
    --output-indicator-new <char>
                          specify the character to indicate a new line instead of '+'
    --output-indicator-old <char>
                          specify the character to indicate an old line instead of '-'
    --output-indicator-context <char>
                          specify the character to indicate a context instead of ' '

Diff rename options
    -B, --break-rewrites[=<n>[/<m>]]
                          break complete rewrite changes into pairs of delete and create
    -M, --find-renames[=<n>]
                          detect renames
    -D, --irreversible-delete
                          omit the preimage for deletes
    -C, --find-copies[=<n>]
                          detect copies
    --[no-]find-copies-harder
                          use unmodified files as source to find copies
    --no-renames          disable rename detection
    --[no-]rename-empty   use empty blobs as rename source
    --[no-]follow         continue listing the history of a file beyond renames
    -l <n>                prevent rename/copy detection if the number of rename/copy targets exceeds given limit

Diff algorithm options
    --minimal             produce the smallest possible diff
    -w, --ignore-all-space
                          ignore whitespace when comparing lines
    -b, --ignore-space-change
                          ignore changes in amount of whitespace
    --ignore-space-at-eol ignore changes in whitespace at EOL
    --ignore-cr-at-eol    ignore carrier-return at the end of line
    --ignore-blank-lines  ignore changes whose lines are all blank
    -I, --[no-]ignore-matching-lines <regex>
                          ignore changes whose all lines match <regex>
    --[no-]indent-heuristic
                          heuristic to shift diff hunk boundaries for easy reading
    --patience            generate diff using the "patience diff" algorithm
    --histogram           generate diff using the "histogram diff" algorithm
    --diff-algorithm <algorithm>
                          choose a diff algorithm
    --anchored <text>     generate diff using the "anchored diff" algorithm
    --word-diff[=<mode>]  show word diff, using <mode> to delimit changed words
    --word-diff-regex <regex>
                          use <regex> to decide what a word is
    --color-words[=<regex>]
                          equivalent to --word-diff=color --word-diff-regex=<regex>
    --[no-]color-moved[=<mode>]
                          moved lines of code are colored differently
    --[no-]color-moved-ws <mode>
                          how white spaces are ignored in --color-moved

Other diff options
    --[no-]relative[=<prefix>]
                          when run from subdir, exclude changes outside and show relative paths
    -a, --[no-]text       treat all files as text
    -R                    swap two inputs, reverse the diff
    --[no-]exit-code      exit with 1 if there were differences, 0 otherwise
    --[no-]quiet          disable all output of the program
    --[no-]ext-diff       allow an external diff helper to be executed
    --[no-]textconv       run external text conversion filters when comparing binary files
    --ignore-submodules[=<when>]
                          ignore changes to submodules in the diff generation
    --submodule[=<format>]
                          specify how differences in submodules are shown
    --ita-invisible-in-index
                          hide 'git add -N' entries from the index
    --ita-visible-in-index
                          treat 'git add -N' entries as real in the index
    -S <string>           look for differences that change the number of occurrences of the specified string
    -G <regex>            look for differences that change the number of occurrences of the specified regex
    --pickaxe-all         show all changes in the changeset with -S or -G
    --pickaxe-regex       treat <string> in -S as extended POSIX regular expression
    -O <file>             control the order in which files appear in the output
    --rotate-to <path>    show the change in the specified path first
    --skip-to <path>      skip the output to the specified path
    --find-object <object-id>
                          look for differences that change the number of occurrences of the specified object
    --diff-filter [(A|C|D|M|R|T|U|X|B)...[*]]
                          select files by diff type
    --max-depth <depth>   maximum tree depth to recurse
    --output <file>       output to a specific file
```

## Existing AI Bridge Context

--- .ai-bridge/current-plan.md ---
1 | # Current Plan
2 |
3 | No plan written yet.
4 |

--- .ai-bridge/agent-status.md ---
1 | # Agent Status
2 |
3 | No implementation agent status written yet.
4 |

--- .ai-bridge/implementation-diff.patch ---
1 |

--- .ai-bridge/codex-status.md ---
1 | # Codex Status
2 |
3 | No Codex status written yet.
4 |

--- .ai-bridge/decisions.md ---
1 | # Decisions
2 |
3 |

--- .ai-bridge/open-questions.md ---
1 | # Open Questions
2 |
3 |

--- .ai-bridge/execution-log.jsonl ---
1 |

## Selected Files

Changed files detected: none
Auto-include important root files: yes
Auto-include changed files: yes
Explicit selected paths: README.md, CHANGELOG.md, requirements.txt, app.py, ui/main_window.py, core/config_manager.py, core/logger.py, core/window_registry.py, backends/capture_backend.py, backends/click_backend.py, tests/test_core_placeholders.py, tests/test_main_window_v11.py, configs/app_config.json
Extra globs: none
Files included below: README.md, requirements.txt, app.py, backends/capture_backend.py, backends/click_backend.py, CHANGELOG.md, configs/app_config.json, core/config_manager.py, core/logger.py, core/window_registry.py, tests/test_core_placeholders.py, tests/test_main_window_v11.py, ui/main_window.py

## File Contents

### README.md

Bytes: 571
SHA-256: 9ce689547922aec38084a7be10e6bb15f1db925ea577d94c44734a53415ddd0a
Lines: 1-27 of 27

```markdown
 1 | # H5 控制台 UI 壳
 2 |
 3 | 这是 H5 干净主线的第一步：仅包含 Python + PySide6 工具型控制台 UI 壳和日志记录行为。
 4 |
 5 | ## 当前范围
 6 |
 7 | - 顶部全局控制条
 8 | - 左侧窗口管理区域
 9 | - 中间配置区
10 | - 右侧实时监控区域
11 | - 底部运行日志与告警区域
12 | - 所有按钮点击只向日志区域写入一行说明日志
13 |
14 | 本版本不接入真实窗口扫描、上号器、拍卖逻辑、同步器、YOLO、OCR、大漠插件，也不打包 EXE。
15 |
16 | ## 安装
17 |
18 | ```bash
19 | pip install -r requirements.txt
20 | ```
21 |
22 | ## 运行
23 |
24 | ```bash
25 | python app.py
26 | ```
27 |
```

### requirements.txt

Bytes: 16
SHA-256: 76dcbcece773bdd5b82ca6273df707c2f38b3801718792693a399624c686eb36
Lines: 1-2 of 2

```text
1 | PySide6>=6.7,<7
2 |
```

### app.py

Bytes: 559
SHA-256: 7b9ff9d18b641e1967375305ceb984edf70311b4324e21cd9bbdb4aed371bcfb
Lines: 1-25 of 25

```python
 1 | import sys
 2 | from pathlib import Path
 3 |
 4 | from PySide6.QtWidgets import QApplication
 5 |
 6 | from core.config_manager import ConfigManager
 7 | from ui.main_window import APP_VERSION, MainWindow
 8 |
 9 |
10 | def main() -> int:
11 |     app = QApplication(sys.argv)
12 |     app.setApplicationName(f"H5 控制台 {APP_VERSION}")
13 |
14 |     config_path = Path(__file__).resolve().parent / "configs" / "app_config.json"
15 |     config = ConfigManager(config_path).load()
16 |
17 |     window = MainWindow(config=config)
18 |     window.show()
19 |
20 |     return app.exec()
21 |
22 |
23 | if __name__ == "__main__":
24 |     raise SystemExit(main())
25 |
```

### backends/capture_backend.py

Bytes: 131
SHA-256: 4ad7ce2a5ad6331337d2c87f7dcfe37cab7ffc03098f6a29fdff169ca07044b2
Lines: 1-6 of 6

```python
1 | class CaptureBackend:
2 |     """Placeholder for future capture backends."""
3 |
4 |     def is_available(self) -> bool:
5 |         return False
6 |
```

### backends/click_backend.py

Bytes: 138
SHA-256: e7bb6bbfd18e104dcfe719550e6f31404e68f1959342f29865414288769cb97e
Lines: 1-6 of 6

```python
1 | class ClickBackend:
2 |     """Placeholder for future click automation backends."""
3 |
4 |     def is_available(self) -> bool:
5 |         return False
6 |
```

### CHANGELOG.md

Bytes: 1652
SHA-256: a6d387c4d31020f4344f47098fc4fcebc704d2423f8f12b57eaf51ca03c26ae4
Lines: 1-32 of 32

```markdown
 1 | # Changelog
 2 |
 3 | ## v1.1.02
 4 |
 5 | - 提供高密度运维版界面，保留原有五区控制台结构。
 6 | - 压缩工具条、分组、表单和日志区间距，提升单屏信息密度。
 7 | - 顶部控制条和窗口表头改为深色工具栏层级，主体继续使用浅色原生控件。
 8 | - 实时监控区增加任务、同步、拍卖和窗口数量的只读运行状态矩阵。
 9 | - 调整三栏比例，为中间配置区保留更多横向空间。
10 | - 所有按钮继续只写入日志，不接入任何实际业务功能。
11 |
12 | ## v1.1.01
13 |
14 | - 调整五区标题层级，窗口管理、实时监控和运行日志标题更紧凑。
15 | - 顶部全局控制按钮增加原生功能图标和启动、暂停、停止状态色。
16 | - 顶部状态信息增加独立边框，提升扫描和运行状态的辨识度。
17 | - 优化窗口表格列宽、表头样式和空表状态摘要。
18 | - 统一配置表单的标签对齐、行距和输入控件样式。
19 | - 日志区使用系统等宽字体，并增加日志与告警数量摘要。
20 | - 保持所有按钮仅写入日志，不接入实际业务功能。
21 |
22 | ## v1.1
23 |
24 | - 主窗口标题升级为 `H5 工具控制台 - UI 壳 v1.1`。
25 | - 程序启动日志增加当前版本输出。
26 | - 顶部控制条精简为扫描窗口、全局启动、全局暂停、全局停止和运行模式。
27 | - 顶部右侧增加账号、任务、同步、拍卖和总体状态文本。
28 | - 中间区域分组标题简化为任务编排、中枢拍卖配置、同步器配置。
29 | - 清理界面中的临时文案，改为正式名称。
30 | - 删除右侧已扫描窗口整理中的导入按钮。
31 | - 保持底部日志等宽字体，所有按钮仍只写日志。
32 |
```

### configs/app_config.json

Bytes: 359
SHA-256: edfd1a36f8d69c978bf25272a715c3faf6d6917934e6726bf316d898aba58395
Lines: 1-19 of 19

```json
 1 | {
 2 |   "window_width": 1280,
 3 |   "window_height": 820,
 4 |   "run_mode": "手动模式",
 5 |   "layout": {
 6 |     "window_width": 420,
 7 |     "window_height": 760,
 8 |     "window_count": 0,
 9 |     "windows_per_row": 3,
10 |     "dynamic_scale_detection": true,
11 |     "speed_multiplier": 1.0
12 |   },
13 |   "available_run_modes": [
14 |     "手动模式",
15 |     "半自动模式",
16 |     "演练模式"
17 |   ]
18 | }
19 |
```

### core/config_manager.py

Bytes: 1690
SHA-256: a37bbff69f84ac6f417371d5d7ec7c43be1261b9a688ef19a448a846e790097b
Lines: 1-53 of 53

```python
 1 | import json
 2 | from copy import deepcopy
 3 | from pathlib import Path
 4 | from typing import Any
 5 |
 6 |
 7 | DEFAULT_CONFIG: dict[str, Any] = {
 8 |     "window_width": 1280,
 9 |     "window_height": 820,
10 |     "run_mode": "手动模式",
11 |     "layout": {
12 |         "window_width": 420,
13 |         "window_height": 760,
14 |         "window_count": 0,
15 |         "windows_per_row": 3,
16 |         "dynamic_scale_detection": True,
17 |         "speed_multiplier": 1.0,
18 |     },
19 |     "available_run_modes": ["手动模式", "半自动模式", "演练模式"],
20 | }
21 |
22 |
23 | class ConfigManager:
24 |     """Minimal JSON config loader/saver for the UI shell."""
25 |
26 |     def __init__(self, config_path: str | Path):
27 |         self.config_path = Path(config_path)
28 |
29 |     def load(self) -> dict[str, Any]:
30 |         if not self.config_path.exists():
31 |             return deepcopy(DEFAULT_CONFIG)
32 |
33 |         with self.config_path.open("r", encoding="utf-8") as config_file:
34 |             loaded = json.load(config_file)
35 |
36 |         return self._merge_defaults(deepcopy(DEFAULT_CONFIG), loaded)
37 |
38 |     def save(self, config: dict[str, Any]) -> None:
39 |         self.config_path.parent.mkdir(parents=True, exist_ok=True)
40 |         with self.config_path.open("w", encoding="utf-8") as config_file:
41 |             json.dump(config, config_file, ensure_ascii=False, indent=2)
42 |             config_file.write("\n")
43 |
44 |     def _merge_defaults(
45 |         self, defaults: dict[str, Any], loaded: dict[str, Any]
46 |     ) -> dict[str, Any]:
47 |         for key, value in loaded.items():
48 |             if isinstance(value, dict) and isinstance(defaults.get(key), dict):
49 |                 defaults[key] = self._merge_defaults(defaults[key], value)
50 |             else:
51 |                 defaults[key] = value
52 |         return defaults
53 |
```

### core/logger.py

Bytes: 366
SHA-256: c6cca17217cbe348abab28319db634cda75f5f77be56ff64f63438dc1014bc97
Lines: 1-13 of 13

```python
 1 | from datetime import datetime
 2 |
 3 |
 4 | class UiLogger:
 5 |     """Small adapter that writes timestamped messages into a text widget."""
 6 |
 7 |     def __init__(self, log_widget):
 8 |         self.log_widget = log_widget
 9 |
10 |     def info(self, message: str) -> None:
11 |         timestamp = datetime.now().strftime("%H:%M:%S")
12 |         self.log_widget.appendPlainText(f"[{timestamp}] {message}")
13 |
```

### core/window_registry.py

Bytes: 619
SHA-256: 7bff8db14b1bc4f4b1e798904580e767015ce7512641846eced0ba6757707489
Lines: 1-30 of 30

```python
 1 | from dataclasses import dataclass
 2 |
 3 |
 4 | @dataclass(slots=True)
 5 | class WindowRecord:
 6 |     selected: bool
 7 |     title: str
 8 |     hwnd: str
 9 |     auction_page: str
10 |     scroll_page: str
11 |
12 |
13 | class WindowRegistry:
14 |     """In-memory placeholder registry for scanned windows."""
15 |
16 |     def __init__(self):
17 |         self._records: list[WindowRecord] = []
18 |
19 |     def add(self, record: WindowRecord) -> None:
20 |         self._records.append(record)
21 |
22 |     def clear(self) -> None:
23 |         self._records.clear()
24 |
25 |     def records(self) -> list[WindowRecord]:
26 |         return list(self._records)
27 |
28 |     def count(self) -> int:
29 |         return len(self._records)
30 |
```

### tests/test_core_placeholders.py

Bytes: 2372
SHA-256: 999f2d9c05c799ef18d6a507b50523f65840a0af070e349567d166c57cabc926
Lines: 1-78 of 78

```python
 1 | import tempfile
 2 | import unittest
 3 | from pathlib import Path
 4 |
 5 | from core.config_manager import ConfigManager, DEFAULT_CONFIG
 6 | from core.logger import UiLogger
 7 | from core.window_registry import WindowRecord, WindowRegistry
 8 |
 9 |
10 | class FakeLogWidget:
11 |     def __init__(self):
12 |         self.lines = []
13 |
14 |     def appendPlainText(self, text):
15 |         self.lines.append(text)
16 |
17 |
18 | class ConfigManagerTests(unittest.TestCase):
19 |     def test_loads_default_config_when_file_is_missing(self):
20 |         with tempfile.TemporaryDirectory() as tmpdir:
21 |             config_path = Path(tmpdir) / "app_config.json"
22 |             manager = ConfigManager(config_path)
23 |
24 |             config = manager.load()
25 |
26 |             self.assertEqual(config["window_width"], DEFAULT_CONFIG["window_width"])
27 |             self.assertIn("run_mode", config)
28 |             self.assertIn("layout", config)
29 |
30 |     def test_save_and_load_round_trips_config(self):
31 |         with tempfile.TemporaryDirectory() as tmpdir:
32 |             config_path = Path(tmpdir) / "app_config.json"
33 |             manager = ConfigManager(config_path)
34 |             config = manager.load()
35 |             config["run_mode"] = "手动模式"
36 |
37 |             manager.save(config)
38 |
39 |             self.assertEqual(manager.load()["run_mode"], "手动模式")
40 |
41 |
42 | class WindowRegistryTests(unittest.TestCase):
43 |     def test_registry_starts_empty_without_hardcoded_business_windows(self):
44 |         registry = WindowRegistry()
45 |
46 |         self.assertEqual(registry.records(), [])
47 |         self.assertEqual(registry.count(), 0)
48 |
49 |     def test_registry_accepts_placeholder_window_records(self):
50 |         registry = WindowRegistry()
51 |         record = WindowRecord(
52 |             selected=False,
53 |             title="测试窗口",
54 |             hwnd="0x000000",
55 |             auction_page="未配置",
56 |             scroll_page="未配置",
57 |         )
58 |
59 |         registry.add(record)
60 |
61 |         self.assertEqual(registry.count(), 1)
62 |         self.assertEqual(registry.records()[0].title, "测试窗口")
63 |
64 |
65 | class UiLoggerTests(unittest.TestCase):
66 |     def test_logger_appends_messages_to_widget(self):
67 |         widget = FakeLogWidget()
68 |         logger = UiLogger(widget)
69 |
70 |         logger.info("点击了扫描窗口，当前仅记录日志，功能未接入")
71 |
72 |         self.assertEqual(len(widget.lines), 1)
73 |         self.assertIn("点击了扫描窗口", widget.lines[0])
74 |
75 |
76 | if __name__ == "__main__":
77 |     unittest.main()
78 |
```

### tests/test_main_window_v11.py

Bytes: 2459
SHA-256: 815b8c5a09f08d0b927bd79fe1a2f2c2b887d601d7dc80ad78f7dc48b308cdf3
Lines: 1-70 of 70

```python
 1 | import os
 2 | import unittest
 3 |
 4 | os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
 5 |
 6 | from PySide6.QtWidgets import QApplication, QGroupBox, QLabel, QPushButton
 7 |
 8 | from core.config_manager import DEFAULT_CONFIG
 9 | from ui.main_window import APP_VERSION, MainWindow
10 |
11 |
12 | class MainWindowV1102Tests(unittest.TestCase):
13 |     @classmethod
14 |     def setUpClass(cls):
15 |         cls.app = QApplication.instance() or QApplication([])
16 |
17 |     def test_window_title_and_startup_log_include_v1102(self):
18 |         window = MainWindow(config=DEFAULT_CONFIG)
19 |
20 |         self.assertEqual(window.windowTitle(), "H5 工具控制台 - UI 壳 v1.1.02")
21 |         self.assertEqual(APP_VERSION, "v1.1.02")
22 |         self.assertIn("当前版本：v1.1.02", window.log_text.toPlainText())
23 |
24 |     def test_visible_text_uses_formal_names_without_placeholder_word(self):
25 |         window = MainWindow(config=DEFAULT_CONFIG)
26 |
27 |         visible_text = []
28 |         visible_text.extend(
29 |             label.text() for label in window.findChildren(QLabel) if label.text()
30 |         )
31 |         visible_text.extend(
32 |             button.text() for button in window.findChildren(QPushButton) if button.text()
33 |         )
34 |         visible_text.append(window.log_text.toPlainText())
35 |
36 |         forbidden_word = "\u5360\u4f4d"
37 |         self.assertNotIn(forbidden_word, "\n".join(visible_text))
38 |
39 |     def test_top_status_text_is_visible(self):
40 |         window = MainWindow(config=DEFAULT_CONFIG)
41 |
42 |         self.assertEqual(
43 |             window.status_label.text(),
44 |             "账号：test | 任务：空闲 | 同步：关闭 | 拍卖：关闭 | 状态：空闲",
45 |         )
46 |
47 |     def test_primary_group_titles_are_concise(self):
48 |         window = MainWindow(config=DEFAULT_CONFIG)
49 |         titles = {group.title() for group in window.findChildren(QGroupBox)}
50 |
51 |         self.assertIn("窗口管理", titles)
52 |         self.assertIn("实时监控", titles)
53 |         self.assertIn("运行日志与告警", titles)
54 |         self.assertIn("运行状态", titles)
55 |
56 |     def test_every_button_appends_one_log_line(self):
57 |         window = MainWindow(config=DEFAULT_CONFIG)
58 |         buttons = window.findChildren(QPushButton)
59 |         initial_line_count = len(window.log_text.toPlainText().splitlines())
60 |
61 |         for button in buttons:
62 |             button.click()
63 |
64 |         final_line_count = len(window.log_text.toPlainText().splitlines())
65 |         self.assertEqual(final_line_count, initial_line_count + len(buttons))
66 |
67 |
68 | if __name__ == "__main__":
69 |     unittest.main()
70 |
```

### ui/main_window.py

Bytes: 21072
SHA-256: 3cfe7518bc4fac270935a3bcd74ba1311813270638974ebcce4ad1c8a0091462
Lines: 1-562 of 562

```python
  1 | from PySide6.QtCore import Qt, Slot
  2 | from PySide6.QtGui import QFontDatabase
  3 | from PySide6.QtWidgets import (
  4 |     QAbstractItemView,
  5 |     QCheckBox,
  6 |     QComboBox,
  7 |     QDoubleSpinBox,
  8 |     QFormLayout,
  9 |     QFrame,
 10 |     QGridLayout,
 11 |     QGroupBox,
 12 |     QHeaderView,
 13 |     QHBoxLayout,
 14 |     QLabel,
 15 |     QLineEdit,
 16 |     QMainWindow,
 17 |     QPlainTextEdit,
 18 |     QPushButton,
 19 |     QScrollArea,
 20 |     QSizePolicy,
 21 |     QSpinBox,
 22 |     QSplitter,
 23 |     QStyle,
 24 |     QTableWidget,
 25 |     QVBoxLayout,
 26 |     QWidget,
 27 | )
 28 |
 29 | from core.logger import UiLogger
 30 | from core.window_registry import WindowRegistry
 31 |
 32 |
 33 | APP_VERSION = "v1.1.02"
 34 |
 35 |
 36 | class MainWindow(QMainWindow):
 37 |     """Fixed console-style UI shell for the first H5 milestone."""
 38 |
 39 |     def __init__(self, config: dict):
 40 |         super().__init__()
 41 |         self.config = config
 42 |         self.window_registry = WindowRegistry()
 43 |         self.logger: UiLogger | None = None
 44 |
 45 |         self.setWindowTitle(f"H5 工具控制台 - UI 壳 {APP_VERSION}")
 46 |         self.resize(
 47 |             int(config.get("window_width", 1280)),
 48 |             int(config.get("window_height", 820)),
 49 |         )
 50 |
 51 |         self._build_ui()
 52 |         self._apply_console_style()
 53 |         if self.logger is not None:
 54 |             self.logger.info(f"程序启动，当前版本：{APP_VERSION}")
 55 |
 56 |     def _build_ui(self) -> None:
 57 |         root = QWidget(self)
 58 |         root.setObjectName("appRoot")
 59 |         root_layout = QVBoxLayout(root)
 60 |         root_layout.setContentsMargins(4, 4, 4, 4)
 61 |         root_layout.setSpacing(4)
 62 |
 63 |         root_layout.addWidget(self._build_global_toolbar())
 64 |
 65 |         vertical_splitter = QSplitter(Qt.Vertical, root)
 66 |         vertical_splitter.setChildrenCollapsible(False)
 67 |         vertical_splitter.addWidget(self._build_main_area())
 68 |         vertical_splitter.addWidget(self._build_log_area())
 69 |         vertical_splitter.setSizes([630, 190])
 70 |         root_layout.addWidget(vertical_splitter, 1)
 71 |
 72 |         self.setCentralWidget(root)
 73 |
 74 |     def _build_global_toolbar(self) -> QWidget:
 75 |         toolbar = QFrame(self)
 76 |         toolbar.setObjectName("globalToolbar")
 77 |         toolbar.setFrameShape(QFrame.StyledPanel)
 78 |         toolbar.setMinimumHeight(38)
 79 |         toolbar.setMaximumHeight(42)
 80 |         layout = QHBoxLayout(toolbar)
 81 |         layout.setContentsMargins(6, 4, 6, 4)
 82 |         layout.setSpacing(4)
 83 |
 84 |         layout.addWidget(
 85 |             self._button("扫描窗口", QStyle.SP_BrowserReload, role="primary")
 86 |         )
 87 |         layout.addWidget(self._button("全局启动", QStyle.SP_MediaPlay, role="start"))
 88 |         layout.addWidget(self._button("全局暂停", QStyle.SP_MediaPause, role="pause"))
 89 |         layout.addWidget(self._button("全局停止", QStyle.SP_MediaStop, role="stop"))
 90 |         layout.addWidget(self._vertical_separator())
 91 |
 92 |         mode_label = QLabel("运行模式")
 93 |         mode_label.setObjectName("toolbarLabel")
 94 |         layout.addWidget(mode_label)
 95 |
 96 |         self.run_mode_combo = QComboBox()
 97 |         self.run_mode_combo.addItems(self.config.get("available_run_modes", []))
 98 |         current_mode = self.config.get("run_mode", "")
 99 |         if current_mode:
100 |             self.run_mode_combo.setCurrentText(current_mode)
101 |         self.run_mode_combo.setMinimumWidth(130)
102 |         layout.addWidget(self.run_mode_combo)
103 |         layout.addStretch(1)
104 |
105 |         status_frame = QFrame(toolbar)
106 |         status_frame.setObjectName("globalStatus")
107 |         status_layout = QHBoxLayout(status_frame)
108 |         status_layout.setContentsMargins(8, 3, 8, 3)
109 |         self.status_label = QLabel("账号：test | 任务：空闲 | 同步：关闭 | 拍卖：关闭 | 状态：空闲")
110 |         self.status_label.setObjectName("globalStatusText")
111 |         self.status_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
112 |         status_layout.addWidget(self.status_label)
113 |         layout.addWidget(status_frame)
114 |
115 |         return toolbar
116 |
117 |     def _build_main_area(self) -> QWidget:
118 |         splitter = QSplitter(Qt.Horizontal, self)
119 |         splitter.setChildrenCollapsible(False)
120 |         splitter.addWidget(self._build_window_manager())
121 |         splitter.addWidget(self._build_feature_config())
122 |         splitter.addWidget(self._build_realtime_monitor())
123 |         splitter.setSizes([355, 575, 310])
124 |         return splitter
125 |
126 |     def _build_window_manager(self) -> QWidget:
127 |         group = QGroupBox("窗口管理")
128 |         layout = QVBoxLayout(group)
129 |         layout.setContentsMargins(6, 7, 6, 6)
130 |         layout.setSpacing(4)
131 |
132 |         select_layout = QHBoxLayout()
133 |         select_layout.addWidget(self._button("一键全选"))
134 |         select_layout.addWidget(self._button("清空全选"))
135 |         select_layout.addStretch(1)
136 |         self.window_summary = QLabel("已扫描：0  |  已选择：0")
137 |         self.window_summary.setObjectName("mutedText")
138 |         select_layout.addWidget(self.window_summary)
139 |         layout.addLayout(select_layout)
140 |
141 |         self.window_table = QTableWidget(0, 5, group)
142 |         self.window_table.setHorizontalHeaderLabels(
143 |             ["选择", "窗口标题", "hwnd", "拍卖页", "滚动页"]
144 |         )
145 |         self.window_table.verticalHeader().setVisible(False)
146 |         self.window_table.setSelectionBehavior(QAbstractItemView.SelectRows)
147 |         self.window_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
148 |         self.window_table.setAlternatingRowColors(True)
149 |         header = self.window_table.horizontalHeader()
150 |         header.setStretchLastSection(False)
151 |         header.setSectionResizeMode(0, QHeaderView.Fixed)
152 |         header.setSectionResizeMode(1, QHeaderView.Stretch)
153 |         header.setSectionResizeMode(2, QHeaderView.Fixed)
154 |         header.setSectionResizeMode(3, QHeaderView.Fixed)
155 |         header.setSectionResizeMode(4, QHeaderView.Fixed)
156 |         self.window_table.setColumnWidth(0, 44)
157 |         self.window_table.setColumnWidth(2, 76)
158 |         self.window_table.setColumnWidth(3, 58)
159 |         self.window_table.setColumnWidth(4, 58)
160 |         self.window_table.setMinimumHeight(220)
161 |         layout.addWidget(self.window_table, 1)
162 |
163 |         action_grid = QGridLayout()
164 |         action_grid.setHorizontalSpacing(4)
165 |         action_grid.setVerticalSpacing(4)
166 |         action_grid.addWidget(self._button("启动窗口任务", role="start"), 0, 0)
167 |         action_grid.addWidget(self._button("暂停窗口任务", role="pause"), 0, 1)
168 |         action_grid.addWidget(self._button("停止窗口任务", role="stop"), 1, 0)
169 |         action_grid.addWidget(self._button("重置窗口任务"), 1, 1)
170 |         layout.addLayout(action_grid)
171 |
172 |         return group
173 |
174 |     def _build_feature_config(self) -> QWidget:
175 |         scroll = QScrollArea(self)
176 |         scroll.setWidgetResizable(True)
177 |         scroll.setFrameShape(QFrame.NoFrame)
178 |
179 |         container = QWidget()
180 |         layout = QVBoxLayout(container)
181 |         layout.setContentsMargins(0, 0, 0, 0)
182 |         layout.setSpacing(5)
183 |
184 |         layout.addWidget(self._build_task_orchestration_group())
185 |         layout.addWidget(self._build_auction_config_group())
186 |         layout.addWidget(self._build_syncer_config_group())
187 |         layout.addStretch(1)
188 |
189 |         scroll.setWidget(container)
190 |         return scroll
191 |
192 |     def _build_task_orchestration_group(self) -> QWidget:
193 |         group = QGroupBox("任务编排")
194 |         layout = QVBoxLayout(group)
195 |         layout.setContentsMargins(6, 8, 6, 6)
196 |         layout.setSpacing(4)
197 |
198 |         form = QFormLayout()
199 |         self._configure_form(form)
200 |         self.task_plan_name = QLineEdit()
201 |         self.task_plan_name.setPlaceholderText("任务方案")
202 |         self.task_interval = QSpinBox()
203 |         self.task_interval.setRange(0, 999999)
204 |         self.task_interval.setSuffix(" ms")
205 |         form.addRow("任务方案", self.task_plan_name)
206 |         form.addRow("执行间隔", self.task_interval)
207 |         layout.addLayout(form)
208 |
209 |         buttons = QHBoxLayout()
210 |         buttons.addWidget(self._button("加载任务方案"))
211 |         buttons.addWidget(self._button("保存任务方案"))
212 |         buttons.addWidget(self._button("编排预检"))
213 |         buttons.addStretch(1)
214 |         layout.addLayout(buttons)
215 |         return group
216 |
217 |     def _build_auction_config_group(self) -> QWidget:
218 |         group = QGroupBox("中枢拍卖配置")
219 |         layout = QVBoxLayout(group)
220 |         layout.setContentsMargins(6, 8, 6, 6)
221 |         layout.setSpacing(4)
222 |
223 |         form = QFormLayout()
224 |         self._configure_form(form)
225 |         self.auction_profile = QLineEdit()
226 |         self.auction_profile.setPlaceholderText("配置名称")
227 |         self.auction_timeout = QSpinBox()
228 |         self.auction_timeout.setRange(0, 999999)
229 |         self.auction_timeout.setSuffix(" ms")
230 |         self.auction_strategy = QComboBox()
231 |         self.auction_strategy.addItems(["策略 A", "策略 B", "策略 C"])
232 |         form.addRow("配置名称", self.auction_profile)
233 |         form.addRow("超时时间", self.auction_timeout)
234 |         form.addRow("策略模板", self.auction_strategy)
235 |         layout.addLayout(form)
236 |
237 |         buttons = QHBoxLayout()
238 |         buttons.addWidget(self._button("保存拍卖配置"))
239 |         buttons.addWidget(self._button("拍卖配置预检"))
240 |         buttons.addWidget(self._button("重置拍卖配置"))
241 |         buttons.addStretch(1)
242 |         layout.addLayout(buttons)
243 |         return group
244 |
245 |     def _build_syncer_config_group(self) -> QWidget:
246 |         group = QGroupBox("同步器配置")
247 |         layout = QVBoxLayout(group)
248 |         layout.setContentsMargins(6, 8, 6, 6)
249 |         layout.setSpacing(4)
250 |
251 |         form = QFormLayout()
252 |         self._configure_form(form)
253 |         self.sync_profile = QComboBox()
254 |         self.sync_profile.addItems(["同步方案 A", "同步方案 B"])
255 |         self.sync_delay = QSpinBox()
256 |         self.sync_delay.setRange(0, 999999)
257 |         self.sync_delay.setSuffix(" ms")
258 |         self.sync_tolerance = QDoubleSpinBox()
259 |         self.sync_tolerance.setRange(0.0, 100.0)
260 |         self.sync_tolerance.setSingleStep(0.1)
261 |         self.sync_tolerance.setSuffix(" %")
262 |         form.addRow("同步方案", self.sync_profile)
263 |         form.addRow("同步延迟", self.sync_delay)
264 |         form.addRow("容差范围", self.sync_tolerance)
265 |         layout.addLayout(form)
266 |
267 |         buttons = QHBoxLayout()
268 |         buttons.addWidget(self._button("保存同步器配置"))
269 |         buttons.addWidget(self._button("同步器预检"))
270 |         buttons.addWidget(self._button("重置同步器配置"))
271 |         buttons.addStretch(1)
272 |         layout.addLayout(buttons)
273 |         return group
274 |
275 |     def _build_realtime_monitor(self) -> QWidget:
276 |         group = QGroupBox("实时监控")
277 |         layout = QVBoxLayout(group)
278 |         layout.setContentsMargins(6, 7, 6, 6)
279 |         layout.setSpacing(5)
280 |
281 |         layout.addWidget(self._build_runtime_status_group())
282 |         layout.addWidget(self._build_auto_window_config_group())
283 |         layout.addWidget(self._build_auction_window_config_group())
284 |         layout.addWidget(self._build_scanned_window_group())
285 |         layout.addStretch(1)
286 |         return group
287 |
288 |     def _build_runtime_status_group(self) -> QWidget:
289 |         group = QGroupBox("运行状态")
290 |         grid = QGridLayout(group)
291 |         grid.setContentsMargins(6, 8, 6, 6)
292 |         grid.setHorizontalSpacing(5)
293 |         grid.setVerticalSpacing(4)
294 |
295 |         status_items = [
296 |             ("任务", "空闲", "idle"),
297 |             ("同步", "关闭", "off"),
298 |             ("拍卖", "关闭", "off"),
299 |             ("窗口", "0", "idle"),
300 |         ]
301 |         for index, (name, value, state) in enumerate(status_items):
302 |             row = index // 2
303 |             column = (index % 2) * 2
304 |             key_label = QLabel(name)
305 |             key_label.setObjectName("statusKey")
306 |             value_label = QLabel(value)
307 |             value_label.setProperty("state", state)
308 |             value_label.setAlignment(Qt.AlignCenter)
309 |             grid.addWidget(key_label, row, column)
310 |             grid.addWidget(value_label, row, column + 1)
311 |
312 |         grid.setColumnStretch(1, 1)
313 |         grid.setColumnStretch(3, 1)
314 |         return group
315 |
316 |     def _build_auto_window_config_group(self) -> QWidget:
317 |         group = QGroupBox("自动化任务窗口配置")
318 |         form = QFormLayout(group)
319 |         self._configure_form(form)
320 |         form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
321 |         form.addRow("宽度", self._spin_from_layout("window_width", 100, 9999, " px"))
322 |         form.addRow("高度", self._spin_from_layout("window_height", 100, 9999, " px"))
323 |         form.addRow("窗口数量", self._spin_from_layout("window_count", 0, 999, ""))
324 |         form.addRow("每行数量", self._spin_from_layout("windows_per_row", 1, 99, ""))
325 |         form.addRow("动态缩放识别", self._checkbox_from_layout("dynamic_scale_detection"))
326 |         return group
327 |
328 |     def _build_auction_window_config_group(self) -> QWidget:
329 |         group = QGroupBox("中枢拍卖窗口配置")
330 |         form = QFormLayout(group)
331 |         self._configure_form(form)
332 |         self.auction_window_title = QLineEdit()
333 |         self.auction_window_title.setPlaceholderText("窗口标题")
334 |         self.speed_multiplier = QDoubleSpinBox()
335 |         self.speed_multiplier.setRange(0.1, 20.0)
336 |         self.speed_multiplier.setSingleStep(0.1)
337 |         self.speed_multiplier.setValue(
338 |             float(self.config.get("layout", {}).get("speed_multiplier", 1.0))
339 |         )
340 |         self.speed_multiplier.setSuffix(" x")
341 |         form.addRow("窗口标题", self.auction_window_title)
342 |         form.addRow("变速倍数", self.speed_multiplier)
343 |         form.addRow("整理窗口", self._button("整理窗口"))
344 |         return group
345 |
346 |     def _build_scanned_window_group(self) -> QWidget:
347 |         group = QGroupBox("已扫描窗口整理")
348 |         layout = QVBoxLayout(group)
349 |         self.scanned_summary = QLabel("已扫描窗口数量：0")
350 |         self.scanned_summary.setObjectName("monitorValue")
351 |         self.scanned_summary.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
352 |         layout.addWidget(self.scanned_summary)
353 |         layout.addWidget(self._button("刷新扫描整理"))
354 |         return group
355 |
356 |     def _build_log_area(self) -> QWidget:
357 |         group = QGroupBox("运行日志与告警")
358 |         layout = QVBoxLayout(group)
359 |         layout.setContentsMargins(6, 7, 6, 6)
360 |         layout.setSpacing(4)
361 |
362 |         controls = QHBoxLayout()
363 |         controls.addWidget(QLabel("窗口过滤"))
364 |         self.log_filter_combo = QComboBox()
365 |         self.log_filter_combo.addItems(["全部窗口"])
366 |         self.log_filter_combo.setMinimumWidth(150)
367 |         controls.addWidget(self.log_filter_combo)
368 |         self.log_summary = QLabel("日志：1  |  告警：0")
369 |         self.log_summary.setObjectName("mutedText")
370 |         controls.addWidget(self.log_summary)
371 |         controls.addStretch(1)
372 |         controls.addWidget(self._button("清空日志", QStyle.SP_DialogResetButton))
373 |         controls.addWidget(self._button("复制日志", QStyle.SP_FileDialogDetailedView))
374 |         controls.addWidget(self._button("导出日志", QStyle.SP_DialogSaveButton))
375 |         layout.addLayout(controls)
376 |
377 |         self.log_text = QPlainTextEdit(group)
378 |         self.log_text.setReadOnly(True)
379 |         self.log_text.setLineWrapMode(QPlainTextEdit.NoWrap)
380 |         self.log_text.setMinimumHeight(130)
381 |         fixed_font = QFontDatabase.systemFont(QFontDatabase.FixedFont)
382 |         fixed_font.setPointSize(9)
383 |         self.log_text.setFont(fixed_font)
384 |         layout.addWidget(self.log_text, 1)
385 |         self.logger = UiLogger(self.log_text)
386 |
387 |         return group
388 |
389 |     def _button(
390 |         self,
391 |         text: str,
392 |         standard_icon: QStyle.StandardPixmap | None = None,
393 |         role: str = "default",
394 |     ) -> QPushButton:
395 |         button = QPushButton(text)
396 |         button.setProperty("role", role)
397 |         if standard_icon is not None:
398 |             button.setIcon(self.style().standardIcon(standard_icon))
399 |         button.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
400 |         button.clicked.connect(lambda checked=False, label=text: self._log_click(label))
401 |         return button
402 |
403 |     def _vertical_separator(self) -> QFrame:
404 |         separator = QFrame(self)
405 |         separator.setFrameShape(QFrame.VLine)
406 |         separator.setFrameShadow(QFrame.Sunken)
407 |         return separator
408 |
409 |     def _configure_form(self, form: QFormLayout) -> None:
410 |         form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
411 |         form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
412 |         form.setHorizontalSpacing(8)
413 |         form.setVerticalSpacing(5)
414 |
415 |     def _spin_from_layout(
416 |         self, key: str, minimum: int, maximum: int, suffix: str
417 |     ) -> QSpinBox:
418 |         spin = QSpinBox()
419 |         spin.setRange(minimum, maximum)
420 |         spin.setValue(int(self.config.get("layout", {}).get(key, minimum)))
421 |         if suffix:
422 |             spin.setSuffix(suffix)
423 |         return spin
424 |
425 |     def _checkbox_from_layout(self, key: str) -> QCheckBox:
426 |         checkbox = QCheckBox("启用")
427 |         checkbox.setChecked(bool(self.config.get("layout", {}).get(key, False)))
428 |         return checkbox
429 |
430 |     @Slot(str)
431 |     def _log_click(self, label: str) -> None:
432 |         self._log_message(f"点击了{label}")
433 |
434 |     def _log_message(self, action: str) -> None:
435 |         if self.logger is not None:
436 |             self.logger.info(f"{action}，当前仅记录日志，功能未接入")
437 |
438 |     def _apply_console_style(self) -> None:
439 |         self.setStyleSheet(
440 |             """
441 |             QWidget#appRoot {
442 |                 background: #dfe2e5;
443 |             }
444 |             QWidget {
445 |                 font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
446 |                 font-size: 11px;
447 |             }
448 |             QFrame#globalToolbar {
449 |                 background: #343a40;
450 |                 border: 1px solid #20252a;
451 |             }
452 |             QFrame#globalStatus {
453 |                 background: #20252a;
454 |                 border: 1px solid #747c84;
455 |             }
456 |             QLabel#toolbarLabel {
457 |                 color: #f3f4f5;
458 |                 font-weight: 600;
459 |             }
460 |             QLabel#globalStatusText {
461 |                 color: #f1f3f5;
462 |             }
463 |             QLabel#mutedText {
464 |                 color: #626970;
465 |             }
466 |             QLabel#monitorValue {
467 |                 background: #ffffff;
468 |                 border: 1px solid #b6bbc0;
469 |                 padding: 4px 6px;
470 |             }
471 |             QLabel#statusKey {
472 |                 color: #565d64;
473 |                 background: #e6e8ea;
474 |                 border: 1px solid #c0c4c8;
475 |                 padding: 3px 5px;
476 |             }
477 |             QLabel[state="idle"] {
478 |                 color: #176b38;
479 |                 background: #edf6ef;
480 |                 border: 1px solid #91b99b;
481 |                 font-weight: 600;
482 |                 padding: 3px 5px;
483 |             }
484 |             QLabel[state="off"] {
485 |                 color: #5f666d;
486 |                 background: #f0f1f2;
487 |                 border: 1px solid #b7bcc1;
488 |                 font-weight: 600;
489 |                 padding: 3px 5px;
490 |             }
491 |             QGroupBox {
492 |                 background: #f3f4f5;
493 |                 border: 1px solid #7f878e;
494 |                 margin-top: 8px;
495 |                 padding: 4px;
496 |             }
497 |             QGroupBox::title {
498 |                 subcontrol-origin: margin;
499 |                 left: 7px;
500 |                 color: #30363b;
501 |                 font-weight: 600;
502 |                 padding: 0 4px;
503 |             }
504 |             QPushButton {
505 |                 min-height: 22px;
506 |                 padding: 1px 7px;
507 |                 border: 1px solid #9da2a7;
508 |                 background: #f5f5f5;
509 |             }
510 |             QPushButton:hover {
511 |                 background: #ffffff;
512 |                 border-color: #5d6770;
513 |             }
514 |             QPushButton:pressed {
515 |                 background: #d9dde1;
516 |             }
517 |             QPushButton[role="primary"] {
518 |                 background: #e7f0f8;
519 |                 border-color: #6d8ca8;
520 |             }
521 |             QPushButton[role="start"] {
522 |                 background: #e5f2e8;
523 |                 border-color: #6f9877;
524 |             }
525 |             QPushButton[role="pause"] {
526 |                 background: #fff2d8;
527 |                 border-color: #b18a45;
528 |             }
529 |             QPushButton[role="stop"] {
530 |                 background: #f8e3e3;
531 |                 border-color: #a86d6d;
532 |             }
533 |             QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
534 |                 min-height: 20px;
535 |                 background: #ffffff;
536 |                 border: 1px solid #a9aeb3;
537 |             }
538 |             QTableWidget {
539 |                 gridline-color: #b8b8b8;
540 |                 background: #ffffff;
541 |                 alternate-background-color: #f3f5f7;
542 |                 selection-background-color: #d9e8f5;
543 |                 selection-color: #111111;
544 |             }
545 |             QHeaderView::section {
546 |                 color: #ffffff;
547 |                 background: #59626b;
548 |                 border: 0;
549 |                 border-right: 1px solid #78818a;
550 |                 border-bottom: 1px solid #373d42;
551 |                 padding: 3px;
552 |             }
553 |             QPlainTextEdit {
554 |                 background: #ffffff;
555 |                 border: 1px solid #a4a9ae;
556 |             }
557 |             QSplitter::handle {
558 |                 background: #c5c9cd;
559 |             }
560 |             """
561 |         )
562 |
```

## Skipped Files

None.
