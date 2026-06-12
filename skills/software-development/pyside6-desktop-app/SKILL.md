---
name: pyside6-desktop-app
description: "Build a standalone PySide6 desktop application with SQLite database from user requirements — database design, modular UI panels, PDF/text processing, API integration, and PyInstaller packaging."
version: 1.1.0
author: Hermes Agent
metadata:
  hermes:
    tags: [pyside6, desktop, sqlite, pyinstaller, windows]
    related_skills: [plan, systematic-debugging]
---

# PySide6 Desktop Application Builder

Use this skill when the user asks to build a desktop application, especially a data-management tool with local storage.

## Workflow

### Phase 0: Requirements Assessment
1. If the user provides a requirements document, extract: target platform, data storage needs, core features, third-party API integrations, deployment format (exe/installer).
2. If requirements are underspecified, ask clarifying questions about: platform (Windows/Mac/Linux), single-user vs multi-user, local vs cloud storage, UI complexity.
3. Write a plan (use `/plan` or write to `.hermes/plans/`) before writing code.

### Phase 1: Project Scaffold
```bash
mkdir -p project/{database,modules,ui,resources/styles,resources/icons}
```
Dependencies (typical):
- `PySide6` — Qt GUI
- `PyMuPDF` (fitz) — PDF text extraction
- `requests` — REST API calls
- `reportlab` — PDF generation
- `pyinstaller` — packaging

### Phase 2: Database Layer
Create `database/__init__.py` with SQLite initialization and `database/db_operations.py` with CRUD operations.

**Pattern:**
```python
# database/__init__.py
import sqlite3, os

DB_PATH = None
def set_db_path(path): ...
def get_connection(): ...
def init_database():
    conn = get_connection()
    conn.executescript("""CREATE TABLE IF NOT EXISTS ...""")
    conn.commit()
```

**Key practices:**
- Use `sqlite3.Row` as row_factory for dict-like access
- Always close connections in each function
- Use `INSERT OR REPLACE` for upserts
- Store JSON arrays as text via `json.dumps`

### Phase 3: Business Logic Modules
Separate into independent modules under `modules/`:
- `modules/pdf_importer.py` — text extraction + text splitting (e.g., by question number)
- `modules/ai_handler.py` — REST API calls with prompt building
- `modules/export_pdf.py` — PDF generation with reportlab
- `modules/knowledge_manager.py` — import/parse structured text
- `modules/stats.py` — query helpers for statistics

### Styling: Using External QSS Instead of Inline Styles

**Prefer external `.qss` files over inline `setStyleSheet()` calls on individual widgets.** This keeps the UI consistent and makes global theme changes (e.g., switching from blue to monochrome) a single-file edit.

See `references/ui-theming-tips.md` for the full monochrome palette reference, dark sidebar design, and inline-to-QSS migration checklist.

**Pattern:** Load the QSS file in `main.py` and use object names (`setObjectName`) to target specific widget types:

```python
# main.py
app = QApplication(sys.argv)
app.setStyle('Fusion')
with open('resources/styles/style.qss', 'r', encoding='utf-8') as f:
    app.setStyleSheet(f.read())
```

```qss
/* style.qss - target by objectName */
QPushButton#navButton {
    text-align: left; padding: 12px 20px; border: none; border-radius: 0;
    background-color: transparent; color: #b0b0b0; font-size: 13px;
    border-left: 3px solid transparent;
}
QPushButton#navButton:hover {
    background-color: #2a2a2a; color: #e0e0e0; border-left: 3px solid #666666;
}
QPushButton#navButton:checked {
    background-color: #2d2d2d; color: #ffffff; font-weight: 600;
    border-left: 3px solid #888888;
}
```

```python
# Usage: just setObjectName, no inline style
btn = QPushButton("卷子管理")
btn.setObjectName("navButton")
btn.setCheckable(True)
```

**Monochrome (black/white/gray) color palette reference:**
- Page background: `#f8f9fa`
- Navigation background: `#1a1a1a` (dark sidebar)
- Navigation text (unselected): `#b0b0b0`, hover: `#e0e0e0`, selected: `#ffffff`
- Primary button: `#333333`, hover: `#555555`, pressed: `#1a1a1a`
- Input border: `#dcdcdc`, focus: `#888888`
- Table header: `#f8f9fa` with 2px bottom border `#e0e0e0`
- Table alternate row: `#fafafa`
- Scrollbar: 8px wide, handle `#cccccc`, track `#f5f5f5`
- Danger button: `#c0392b`, Success button: `#27ae60`

### Phase 4: UI Panels
Each major feature gets its own panel class in `ui/panel_*.py`. All panels share:
- A `setup_ui()` method that builds the layout
- A `load_data()` method that queries the database
- They're stacked in `QStackedWidget` in the main window

**Main window pattern (`ui/main_window.py`):**
```python
from PySide6.QtWidgets import QMainWindow, QStackedWidget, QPushButton, ...
class MainWindow(QMainWindow):
    def __init__(self):
        self.stack = QStackedWidget()
        self.stack.addWidget(PapersPanel())
        self.stack.addWidget(InputPanel())
        # ...
    def switch_page(self, name):
        self.stack.setCurrentIndex(mapping[name])
```

**Navigation pattern:** Left sidebar with checkable `QPushButton`s, right side `QStackedWidget`. Use `QSS` for styling.

**NavButton pattern (reusable class):**
```python
class NavButton(QPushButton):
    def __init__(self, text):
        super().__init__(text)
        self.setMinimumHeight(42)
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton { text-align: left; padding-left: 20px; border: none;
                          background: transparent; color: #333; font-size: 14px; }
            QPushButton:hover { background-color: #e3f2fd; }
            QPushButton:checked { background-color: #1976D2; color: white; font-weight: bold; }
        """)
```
Usage: Create buttons, add to a vertical layout. Connect each to a `switch_page` method that calls `stack.setCurrentIndex(idx)`. Track which button is checked by always unchecking all first before setting the sender as checked.

### Phase 5: Entry Point (`main.py`)
```python
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PySide6.QtWidgets import QApplication
from database import init_database, set_db_path
from ui.main_window import MainWindow

def main():
    # Store data in a user-accessible location, NOT in AppData by default
    # unless the user explicitly asked for it. Use a nearby 'data/' folder
    # for portable usage, or a dedicated path like D:\\\\AppName\\\\data\\\\
    app_data = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
    os.makedirs(app_data, exist_ok=True)
    set_db_path(os.path.join(app_data, 'app.db'))
    init_database()
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    with open('resources/styles/style.qss') as f:
        app.setStyleSheet(f.read())
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
```

**Data storage location rule:** When the user specifies a custom path (e.g. `D:\考公错题管理\data\`), use it exactly. When the user doesn't specify, default to `<project_root>/data/` for portable apps. Only use `%LOCALAPPDATA%` for installed/scoped apps. The `main.py` `set_db_path()` call overrides whatever `database/__init__.py` defaults to, so both paths are fully controlled from one place.

### Phase 6: PyInstaller Packaging
```bash
pyinstaller --noconfirm --windowed --name 'AppName' \
  --add-data 'resources/styles/style.qss;resources/styles' \
  --hidden-import database --hidden-import database.db_operations \
  --hidden-import modules.pdf_importer --hidden-import modules.ai_handler \
  --hidden-import modules.export_pdf --hidden-import modules.knowledge_manager \
  --hidden-import ui.main_window \
  --hidden-import ui.panel_* \
  main.py
```

**After build:** The exe is at `dist/AppName/AppName.exe`. Test on a clean machine to verify no missing DLLs.

## Common Patterns

### PDF Text Extraction (PyMuPDF)
```python
import fitz
def extract_text_from_pdf(path):
    doc = fitz.open(path)
    text = "".join(page.get_text() for page in doc)
    doc.close()
    return text
```

### Splitting Text by Number Pattern
Use regex to match question numbers: `^(\d+)\.`, `^(\d+)、`, `^(\d+)\)`, `^（(\d+)）`
```python
QUESTION_PATTERNS = [(re.compile(r'^(\d+)\.(?!\d)'), r'\1.')]
for pattern, _ in QUESTION_PATTERNS:
    m = pattern.match(stripped)
    if m: qno = m.group(1)
```

### AI API Call Pattern (Structured JSON Output)
```python
def call_api(api_key, prompt, model="deepseek-chat"):
    resp = requests.post(
        "https://api.deepseek.com/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a professional analyst. Return JSON only."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1,  # Low temp for structured output
            "max_tokens": 2000
        },
        timeout=60
    )
    content = resp.json()['choices'][0]['message']['content']
    return _extract_json(content)

def _extract_json(text):
    \"\"\"Extract JSON from AI response text, handling markdown code blocks.\"\"\"
    m = re.search(r'```(?:json)?\s*\n?(.*?)```', text, re.DOTALL)
    if m:
        text = m.group(1)
    m = re.search(r'\{.*\}', text, re.DOTALL)
    if m:
        return json.loads(m.group(0))
    return {"error": "Could not parse JSON", "raw": text[:500]}
```

**Prompt engineering for structured extraction:**
- Set `temperature=0.1` to reduce creativity
- Include a `system` message that specifies the output format upfront
- Include the allowed values list (e.g. knowledge points) in the prompt and tell the AI it MUST choose from that list
- Request JSON format explicitly in the prompt with a template
- After receiving the response, extract JSON with `_extract_json()` which handles ```json blocks and bare {} objects
- Wrap API-calling functions in `try/except` and return `{"error": msg}` on failure rather than crashing

### PDF Export (reportlab)
```python
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
doc = SimpleDocTemplate(output_path, pagesize=A4)
elements = [Paragraph(title, style), Spacer(1, 10*mm)]
doc.build(elements)
```

## Pitfalls

- **QSS file not loading after PyInstaller**: Use `--add-data 'path;destination'` with semicolon separator on Windows. Verify the file is included by checking the build log for "copying datas".
- **Hidden imports**: PyInstaller doesn't auto-detect `from X import Y` when X is a package in your project. List all custom modules with `--hidden-import`. Best practice: list every module in your `database/`, `modules/`, and `ui/` packages explicitly.
- **Cross-module import trap in `__init__.py`**: If a function (e.g. `get_db_path`) is defined in `database/__init__.py` but a panel imports it via `from database.db_operations import get_db_path`, the PyInstaller-packaged exe will crash with `ImportError: cannot import name 'get_db_path' from 'database.db_operations'`. The function must either be imported from the correct module (`from database import get_db_path`) OR be re-exported in `db_operations.py` via `from . import get_connection, get_db_path`. **Always verify before packaging**: `python -c "from database.db_operations import ALL_NAMES_YOUR_PANELS_IMPORT"`.
- **Windows path issue with PyInstaller**: `sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))` must be at the top of main.py so imports work both in dev and after packaging. Without this, packaged exe can't find `database/`, `modules/`, `ui/` packages.
- **Chinese characters in PDF**: PyMuPDF handles them natively, but fonts for reportlab export need `fontName='STSong-Light'` or similar CJK font alias. Without a CJK font, reportlab will silently omit Chinese text from the generated PDF.
- **reportlab on Windows**: May need to register CJK fonts manually. Use `reportlab.pdfbase.ttfonts.TTFont` for custom font files. Alternatively, use `fontName='STSong-Light'` which maps to the built-in Adobe font on most systems.
- **Data storage location**: Storing data next to the exe in `data/` makes the app portable (USB stick, copy to another PC). Storing in `%LOCALAPPDATA%` is standard for installed apps. **Ask the user** which they prefer. When the user explicitly provides a path (e.g. `D:\app\data\`), use it directly via `set_db_path()` in main.py — this overrides any default path in `database/__init__.py`.
- **PySide6 exe size**: Expect 50-70MB for a PySide6 app packaged with PyInstaller. This is normal — it bundles Qt DLLs. Don't let the user worry about it.
- **Backup for local SQLite**: Provide a one-click backup function using `shutil.copy2(db_path, backup_path)` into a `data/backup/` directory. This is critical for local-only apps with no cloud sync. Always show the backup path in the success message so the user knows where it went.
- **Verify after build**: Always run `python -m py_compile` on every .py file before packaging to catch syntax errors that only surface at runtime inside the exe. Run: `for f in $(find . -name '*.py' -not -path '*/dist/*' -not -path '*/build/*' -not -path '*/venv/*'); do python -m py_compile "$f" || echo "FAIL: $f"; done`
- **PowerShell inline command encoding pitfall**: Do NOT use PowerShell inline `-Command "..."` mode with Chinese characters in shortcut paths — it will fail with `ParserError` on multi-byte characters. Use a temporary `.vbs` file with `cscript` or a `.ps1` file with `utf-8-sig` encoding. See `python-desktop-app` skill's copy under "Phase 6: Moving the App" for the exact approved code.
- **Rebuilding after moving**: If the project folder is moved to a new drive, update the database path in `main.py` and rebuild with PyInstaller. The old exe hardcodes the old path.
- **Creating shortcuts on Windows**: Use a Python script that generates a utf-8-sig-encoded `.ps1` file and runs it — this handles Chinese usernames and paths reliably:
  ```python
  import os
  desktop = os.path.join(os.path.expanduser("~"), "Desktop")
  target = r"D:\App\dist\app.exe"
  link_name = os.path.join(desktop, "快捷方式.lnk")

  ps_script = f'''
  $ws = New-Object -ComObject WScript.Shell
  $s = $ws.CreateShortcut("{link_name}")
  $s.TargetPath = "{target}"
  $s.WorkingDirectory = "D:\\App\\dist"
  $s.Save()
  '''

  ps_file = os.path.join(os.path.dirname(__file__), "_mklnk.ps1")
  with open(ps_file, 'w', encoding='utf-8-sig') as f:
      f.write(ps_script)

  os.system(f'powershell -ExecutionPolicy Bypass -File "{ps_file}" 2>&1')
  os.remove(ps_file)
  ```
  **Why not VBScript?** The VBS `WshShell.SpecialFolders("Desktop")` approach corrupts multi-byte characters in usernames (e.g. `C:\Users\郑\Desktop` becomes `C:\Users\֣\Desktop`) on some Windows configurations, creating the shortcut at a wrong path. The Python + utf-8-sig .ps1 approach avoids this by generating the script outside of the terminal encoding and running it through PowerShell's file-based invocation rather than inline `-Command` parsing.
## qfluentwidgets (PySide6-Fluent-Widgets) — Win11 Native UI

When the user wants a **Windows 11 Fluent Design** look (Mica acrylic, rounded cards, NavigationView sidebar, built-in light/dark theme), use `qfluentwidgets` instead of hand-writing QSS for a custom navbar.

### Installation

```bash
uv pip install PySide6-Fluent-Widgets
```

### Key Architecture — FluentWindow

`FluentWindow` provides everything out of the box:
- Custom title bar with app icon + title
- Mica/acrylic translucent background (`setMicaEffectEnabled(True)`)
- Left NavigationView (NavigationInterface) with icons + text
- Built-in light/dark theme switching
- Minimize/maximize/close buttons

```python
from qfluentwidgets import FluentWindow, FluentIcon, NavigationItemPosition

class MainWindow(FluentWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("应用名")
        self.resize(1280, 800)
        self.setMicaEffectEnabled(True)
        
        # Create sub-interfaces (each is a QWidget)
        self.page1 = SomePanel()
        self.page2 = AnotherPanel()
        
        # Add navigation items — icon + text, position=BOTTOM for settings
        self.addSubInterface(self.page1, FluentIcon.DOCUMENT, "页面一")
        self.addSubInterface(self.page2, FluentIcon.EDIT, "页面二")
        self.addSubInterface(
            self.settings_page, FluentIcon.SETTING, "设置",
            position=NavigationItemPosition.BOTTOM
        )
```

### Available Icons (FluentIcon)

174 icons available: `DOCUMENT`, `EDIT`, `LIBRARY`, `PIE_SINGLE`, `SAVE_AS`, `TAG`, `SETTING`, `DELETE`, `ADD`, `SEARCH`, `SHARE`, `HELP`, `HOME`, `SYNC`, `CANCEL`, `ACCEPT`, `INFO`, `WARNING`, `DOWNLOAD`, `FOLDER`, `CALENDAR`, `FILTER`, `HISTORY`, `LABEL`, `QRCODE`, etc.

### FluentWidget Components

Use these instead of raw PySide6 widgets for consistent styling:

| PySide6 Widget | Fluent Equivalent |
|----------------|-------------------|
| `QPushButton` | `PrimaryPushButton` (accent), `PushButton` (neutral) |
| `QLabel` | `BodyLabel`, `SubtitleLabel`, `CaptionLabel`, `StrongBodyLabel` |
| `QComboBox` | `ComboBox` |
| `QLineEdit` / `QTextEdit` | `LineEdit`, `TextEdit` (password: `PasswordLineEdit`) |
| `QTableWidget` | `TableWidget` (Fluent-styled) |
| `QTreeWidget` | `TreeWidget` |
| `QGroupBox` | `SettingCardGroup` + `SettingCard` (for settings pages) |
| `QCheckBox` | `SwitchButton` |
| `InfoBar` | `InfoBar.success()`, `.error()`, `.warning()`, `.info()` (top toast) |
| Progress ring | `IndeterminateProgressRing` |
| Search box | `SearchLineEdit` |
| Date picker | `DatePicker` |

### Card Layout Pattern

```python
from qfluentwidgets import CardWidget, BodyLabel

class MyPanel(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        
        card = CardWidget(self)
        card_layout = QVBoxLayout(card)
        card_layout.addWidget(SubtitleLabel("标题"))
        card_layout.addWidget(BodyLabel("内容"))
        layout.addWidget(card)
```

### Key Pitfalls with qfluentwidgets

- **PyInstaller packaging**: Add `--collect-all qfluentwidgets --collect-all PySide6` to ensure all QSS/resource files and Qt plugins are included. Without these flags, the packaged exe may show unstyled widgets, miss icon themes, or fail with missing plugin errors.
- **Expected exe size**: qfluentwidgets itself is ~50MB; total packaged exe size ~150-200MB. This is the cost of the full Fluent Design rendering engine. If size is a concern, revert to hand-written QSS with the monochrome palette (see Phase 3).
- **FluentWindow replaces QMainWindow** — you cannot subclass both. Drop-in replacement: `class MainWindow(FluentWindow)` instead of `class MainWindow(QMainWindow)`.
- **`addSubInterface` registers the widget in both the NavigationView and the content StackedWidget** — the FluentWindow manages the stack internally. Do NOT manually add to a QStackedWidget.
- **`addSubInterface` requires non-empty objectName**: Every interface passed to `addSubInterface()` must have `setObjectName()` set to a non-empty string before the call. `FluentWindow` uses object names internally for route resolution — an empty objectName raises `ValueError: The object name of 'interface' can't be empty string.` Always add `.setObjectName("someName")` to every panel before passing it to `addSubInterface()`.
- **`currentItemChanged` signal connection**: Connect via `self.navigationInterface.currentItemChanged.connect(self.handler)` — NOT via `self.connect(...)`. The FluentWindow itself does not have a `currentItemChanged` signal; the signal is on the `navigationInterface` child object.
- **`.connect()` vs `QObject.connect()`**: Do NOT use the old-style `self.connect(obj, signal, handler)`. In PySide6, use `obj.signal.connect(handler)` directly. The old-style two-argument form is not available on all objects and can cause cryptic errors.
- **`QHeaderView.Stretch` is an enum value, not an instance attribute**: Use `QHeaderView.Stretch` not `self.table.horizontalHeader().Stretch`. The latter works in PyQt5 but NOT in PySide6. Always import and reference the enum directly.
- **`TreeWidget` from qfluentwidgets works, but `TreeWidgetItem` does NOT exist in its exports**: Use `PySide6.QtWidgets.QTreeWidgetItem` for tree items instead. The fluent-styled TreeWidget accepts standard QTreeWidgetItem just fine.
- **NavigationItemPosition.BOTTOM** is an enum value, not a string. Pass the object, not `'BOTTOM'`.
- **Thread safety**: Same as PySide6 — use `QTimer.singleShot` or signals for UI updates from background threads.

- **`InfoBar` positional-args trap (subagent-generated code)**: Subagents often generate `InfoBar.warning(self, "title", "content", duration=3000)` which crashes at runtime. The correct signature is: `InfoBar.warning(title="title", content="content", parent=self, duration=3000)`. **Always verify every InfoBar call** after subagent rewrites — this is the single most common bug in qfluentwidgets subagent output. Check with: `grep -n 'InfoBar\.(success|warning|error)(' ui/panel_*.py | grep -v 'title='`

- **`ComboBox.setEditable(True)` crashes**: qfluentwidgets `ComboBox` does NOT have `setEditable()`. Use `EditableComboBox` instead (imported from `qfluentwidgets`). This is a common subagent replacement error — subagents swap `QComboBox` to `ComboBox` but keep `setEditable(True)` calls.

- **`DatePicker` lacks `setSpecialValueText()`**: qfluentwidgets `DatePicker` is a custom widget backed by `QPushButton`, not `QDateEdit`. Methods like `setSpecialValueText("不限")` do not exist. Remove these calls; if you need placeholder text, use a `CaptionLabel` next to the picker.

- **`ComboBox.addItem(text, icon=None, userData=None)` — second positional arg is `icon`, NOT `userData`**: qfluentwidgets `ComboBox` inherits from `ComboBoxBase` which defines `addItem(self, text, icon=None, userData=None)`. Passing a second positional argument (e.g. `addItem("name", id)`) assigns it to `icon`, so `currentData()` returns `None`. **Always use the keyword form:**
  ```python
  # WRONG — id goes to icon, currentData() returns None
  self.cmb.addItem(f"{p['name']}", p['id'])

  # CORRECT
  self.cmb.addItem(f"{p['name']}", userData=p['id'])

  # "全部" placeholder
  self.cmb.addItem("全部", userData="")
  ```
  **Scan every `addItem` call** after any subagent rewrite — this is the second-most-common bug after InfoBar positional args. Check with: `grep -Pn '\.addItem\([^,]+,\s+(?!userData)' ui/panel_*.py`

- **`TableWidget.Item` does NOT exist — must use `QTableWidgetItem`**: qfluentwidgets `TableWidget` does NOT expose an `.Item` class attribute. This matches the `TreeWidgetItem` pattern (Error 2 in debugging transcript). Always import `QTableWidgetItem` from `PySide6.QtWidgets`:
  ```python
  # WRONG — AttributeError: type object 'TableWidget' has no attribute 'Item'
  self.table.setItem(i, 0, TableWidget.Item(p['name']))

  # CORRECT
  from PySide6.QtWidgets import QTableWidgetItem
  self.table.setItem(i, 0, QTableWidgetItem(p['name']))
  ```
  **Scan for this pattern** with: `grep -rn 'TableWidget\.Item\b' ui/panel_*.py`

See `references/qfluentwidgets-debugging-transcript.md` for the full debugging transcript with each error's exact stack trace, root cause analysis, and batch-fix shell commands.

### Settings Page Pattern with SettingCardGroup

```python
from qfluentwidgets import SettingCardGroup, SettingCard, PasswordLineEdit, FluentIcon
from qfluentwidgets import PushSettingCard, PrimaryPushSettingCard

class SettingsPanel(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)

        # API Key group
        api_group = SettingCardGroup("DeepSeek API 配置", self)
        self.api_card = SettingCard(FluentIcon.KEY, "API Key", "输入你的 DeepSeek API Key", api_group)
        self.api_input = PasswordLineEdit(self.api_card)
        self.api_card.hBoxLayout.addWidget(self.api_input)
        api_group.addSettingCard(self.api_card)
        layout.addWidget(api_group)

        # Backup group
        backup_group = SettingCardGroup("数据备份", self)
        backup_card = PrimaryPushSettingCard("一键备份", FluentIcon.SYNC, "备份数据库", backup_group)
        backup_card.clicked.connect(self.do_backup)
        backup_group.addSettingCard(backup_card)
        layout.addWidget(backup_group)

        layout.addStretch()
```

This is the idiomatic qfluentwidgets settings page pattern — clean, scrollable, each option in its own card with icon + title + description + action widget.

## Verification

After each phase, verify by running a small test script:
1. `python -c "from database import init_database; print(init_database())"` — DB works
2. `python -c "from modules.pdf_importer import split_questions; print(split_questions(test_text))"` — text splitting works
3. `python -m py_compile main.py` — syntax check (do for all .py files)
4. **Pre-build cross-import check**: Run `python -c "from database.db_operations import ALL_NAMES_YOUR_PANELS_IMPORT"` to catch `ImportError` bugs that only surface inside the packaged exe. Check every import chain — if panel X imports function Y from module Z, make sure Z actually exports Y.
5. Double-click the exe on a machine without Python — standalone works
6. Run `pyinstaller --noconfirm` and check the log ends with "Build complete! The results are available in:" — build success indicator
7. **Validate the built exe**: Run `file dist/AppName/AppName.exe` and confirm output includes **"PE32+ executable for MS Windows ... GUI"**. If it says "PE32" (32-bit) or "console" instead of "GUI", the build flags are wrong. Also check file size — PySide6 apps typically 50-70MB; a <10MB exe means missing dependencies.

## Parallel Panel Rewriting with delegate_task

When a desktop app has 5-7 panels that all need the same style upgrade (e.g., replacing PySide6 widgets with qfluentwidgets equivalents), use `delegate_task` with multiple tasks to rewrite panels in parallel:

```python
delegate_task(...)
```

**Pitfall:** Max 3 concurrent children. Split into batches of 3 if you have more panels. Each subagent gets an isolated terminal — they cannot see each other's work. If panel A and panel B share imports, both will add them redundantly; that's fine and gets deduplicated in post-processing.

## Reference Files

- `references/desktop-app-patterns.md` — Aggregated patterns from archived projects (DB schema, AI integration, shortcut creation).  
- `references/kaogong-app-example.md` — ⚠️ Archived. Project deleted by user. Kept for historical patterns only.  
- `references/mcp-windows-chinese-path.md` — MCP server registration workaround for Chinese-named user directories on Windows (absorbed from `python-desktop-app`).
- `references/qfluentwidgets-debugging-transcript.md` — Full debugging transcript with exact stack traces for ComboBox, TableWidget, InfoBar, and other qfluentwidgets errors.  
- `references/qfluentwidgets-design-spec.md` — Win11 Fluent Design specifications.  
- `references/ui-theming-tips.md` — Monochrome palette and QSS migration guide.
        {"goal": "Rewrite panel C with Fluent components", "context": "Rules: ..."},
    ],
    toolsets=["terminal", "file"]
)
```

**Rules for the context string (passed to every subagent):**
- List the exact component mapping (e.g. `QPushButton → PrimaryPushButton`, `QGroupBox → CardWidget`)
- State the import requirements (`from qfluentwidgets import ...`)
- State the layout constants (`margins=24px`, `card padding=16px`, `spacing=12px`)
- Explicitly say "preserve ALL business logic methods — only change UI components and imports"
- List each method name that must be preserved so the subagent doesn't accidentally strip it
- Specify which files NOT to touch (e.g., `do NOT modify main.py, database/*, or modules/*`)

**Pitfall:** Max 3 concurrent children. Split into batches of 3 if you have more panels. Each subagent gets an isolated terminal — they cannot see each other's work. If panel A and panel B share imports, both will add them redundantly; that's fine and gets deduplicated in post-processing.
