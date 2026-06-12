---
name: python-desktop-app
description: "Build a Python desktop application with PySide6, SQLite, and third-party APIs on Windows — scaffold, database, PDF extraction, AI integration, export, and PyInstaller packaging."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [python, desktop, pyside6, sqlite, pyinstaller, gui, windows]
    related_skills: [academic-homework, ocr-and-documents, humanizer]
---

# Python Desktop App Builder

Build a self-contained Windows desktop application in Python with PySide6 GUI, SQLite local storage, and optional AI API integration. Everything from scaffold to single-file PyInstaller exe.

## Trigger Conditions

Load this skill when the user says:
- "帮我做一个桌面软件" / "做个桌面工具"
- "用 PySide6 写一个界面"
- "打包成 exe 双击就能用"
- "考公错题管理" / "错题本" / "个人用的 Windows 软件"

## Phase 1: Project Scaffold

```
project-root/
├── main.py                    # Entry point
├── database/
│   ├── __init__.py            # DB init, get_connection()
│   └── db_operations.py       # CRUD functions
├── modules/
│   ├── __init__.py
│   ├── pdf_importer.py        # PyMuPDF text extraction
│   ├── ai_handler.py          # REST API calls (DeepSeek etc.)
│   ├── export_pdf.py          # reportlab PDF generation
│   └── knowledge_manager.py   # Knowledge base parsing
├── ui/
│   ├── __init__.py
│   ├── main_window.py         # Nav + StackedWidget
│   ├── panel_papers.py        # One panel per feature
│   ├── panel_input.py
│   ├── panel_browser.py
│   ├── panel_stats.py
│   ├── panel_export.py
│   └── panel_settings.py
├── resources/
│   └── styles/
│       └── style.qss          # Qt stylesheet
├── requirements.txt
└── build.spec                 # PyInstaller spec
```

### Database layer pattern (see `references/`):
- `database/__init__.py` — single module with `set_db_path()`, `get_db_path()`, `init_database()`, `get_connection()`
- `database/db_operations.py` — thin wrappers: one function per SQL operation, return dicts (sqlite3.Row), close connection each time
- All path defaults resolve to `data/kaogong.db` relative to project root, but `main.py` overrides this during startup

## Phase 2: Dependencies

```bash
uv pip install PySide6 PyMuPDF requests reportlab pyinstaller --quiet
```

- `PySide6` — Qt for Python (use `PySide6.QtWidgets`, not `PyQt6`)
- `PyMuPDF` (fitz) — lightweight PDF text extraction, no OCR
- `reportlab` — generate new PDF files from code
- `requests` — HTTP calls to AI APIs (DeepSeek, OpenAI, etc.)
- `pyinstaller` — bundle to single .exe

## Phase 3: GUI Architecture (PySide6)

### Main Window Pattern

```python
from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QStackedWidget, QLabel

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("App Title")
        self.setMinimumSize(1100, 700)
        
        # Central widget with horizontal layout
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Left: fixed-width nav (180px)
        nav = QWidget()
        nav.setFixedWidth(180)
        nav.setStyleSheet("background-color: #ffffff; border-right: 1px solid #e0e0e0;")
        
        # Right: stacked content area
        self.stack = QStackedWidget()
        main_layout.addWidget(nav)
        main_layout.addWidget(self.stack, 1)
```

### Navigation Buttons Pattern

```python
class NavButton(QPushButton):
    def __init__(self, text):
        super().__init__(text)
        self.setCheckable(True)
        self.setMinimumHeight(42)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton { text-align: left; padding-left: 20px; border: none;
                          border-radius: 0; background: transparent; font-size: 14px; }
            QPushButton:hover { background-color: #e3f2fd; }
            QPushButton:checked { background-color: #1976D2; color: white; font-weight: bold; }
        """)
```

### QSS Styling

Save as `resources/styles/style.qss`. Key patterns:
- `#sectionTitle`, `#btnDanger`, `#btnSecondary`, `#btnSuccess` for named buttons
- `QGroupBox` with styled title
- `alternate-background-color` for tables/lists
- Font: `Microsoft YaHei` (Chinese-friendly)

Load with:
```python
app = QApplication(sys.argv)
app.setStyle('Fusion')
qss_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources', 'styles', 'style.qss')
if os.path.exists(qss_path):
    with open(qss_path, 'r', encoding='utf-8') as f:
        app.setStyleSheet(f.read())
font = QFont("Microsoft YaHei", 10)
app.setFont(font)
```

## Phase 4: Common Module Patterns

### PDF Text Extraction (PyMuPDF)

```python
import fitz
def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text() + "\n"
    doc.close()
    return text
```

**Note**: `get_text()` from PyMuPDF extracts the text layer only — images, charts, and scanned content are NOT captured. This is by design; the user explicitly stated their PDFs are text-based.

### Question Number Splitting

Uses regex patterns to split exam papers into individual questions:

```python
QUESTION_PATTERNS = [
    (re.compile(r'^(\d+)\.(?!\d)'), r'\1.'),       # 1.
    (re.compile(r'^(\d+)、(?!\d)'), r'\1、'),        # 1、
    (re.compile(r'^(\d+)\)'), r'\1)'),              # 1)
    (re.compile(r'^（(\d+)）'), r'\1'),              # （1）
    (re.compile(r'^\((\d+)\)'), r'\1'),             # (1)
]
```

### AI API Call (DeepSeek)

```python
import requests, json

def call_deepseek(api_key, prompt, model="deepseek-chat"):
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    data = {
        "model": model,
        "messages": [
            {"role": "system", "content": "你是一个专业的XXX分析师。"},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1,
        "max_tokens": 2000
    }
    resp = requests.post(
        "https://api.deepseek.com/chat/completions",
        headers=headers, json=data, timeout=60
    )
    if resp.status_code == 200:
        content = resp.json()['choices'][0]['message']['content']
        return _extract_json(content)
    return {"error": f"API错误: {resp.status_code}"}
```

Prompt design: instruct the AI to output **JSON only**, with a strict schema. Include a knowledge point whitelist as context. Set `temperature=0.1` for consistent structuring.

### PDF Export (reportlab)

```python
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

def export_to_pdf(questions, output_path, hide_answer=False):
    doc = SimpleDocTemplate(output_path, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm)
    elements = []
    # Build Paragraphs with styles...
    doc.build(elements)
```

## Phase 5: PyInstaller Packaging

```bash
pyinstaller --noconfirm --windowed --name 'AppName' \
  --add-data 'resources/styles/style.qss;resources/styles' \
  --hidden-import database \
  --hidden-import database.db_operations \
  --hidden-import modules.pdf_importer \
  --hidden-import modules.ai_handler \
  --hidden-import modules.export_pdf \
  --hidden-import ui.main_window \
  --hidden-import ui.panel_* \
  main.py
```

**Key flags:**
- `--windowed` — no console window (for GUI apps)
- `--noconfirm` — skip confirmation prompts
- `--add-data` — include resource files (semicolon separator on Windows, colon on Linux/Mac)
- `--hidden-import` — force inclusion of dynamically-imported modules (essential for `python-docx`, `reportlab`, and your own package modules)

**Output**: `dist/AppName/AppName.exe` (single folder; the .exe inside is self-contained)

## Phase 6: Moving the App to a Different Drive

When the user wants to move the project folder from C: to D: (or any other drive):

1. Copy the entire project folder to the new location
2. Update `main.py` to point the database path to the new location
3. Update any hardcoded paths in the source code (backup directories, etc.)
4. Remove the old folder from C:
5. Create a desktop shortcut pointing to the new exe path

**Desktop shortcut** (PowerShell method):
```powershell
$ws = New-Object -ComObject WScript.Shell
$sc = $ws.CreateShortcut("C:\Users\用户名\Desktop\AppName.lnk")
$sc.TargetPath = "D:\Project\dist\AppName\AppName.exe"
$sc.WorkingDirectory = "D:\Project\dist\AppName"
$sc.Save()
```

**⚠️ PowerShell inline command encoding pitfall:** Do NOT use inline `-Command "..."` mode with Chinese characters in the shortcut path or target path — PowerShell will fail with `ParserError` on multi-byte characters in `-Command` mode, even when the script content is valid. Always use one of the verified approaches below:

**Method A: VBS file (most reliable for Chinese paths)**
Write to a temporary `.vbs` file and run with `cscript`:
```vbs
Set ws = CreateObject("WScript.Shell")
Set sc = ws.CreateShortcut("C:\Users\用户\Desktop\AppName.lnk")
sc.TargetPath = "D:\path\to\exe"
sc.WorkingDirectory = "D:\path\to\dist"
sc.Save()
```
Run with: `cscript //nologo temp.vbs`

**Method B: PowerShell script file (utf-8-sig encoding)**
Write the script to a `.ps1` file with UTF-8 BOM (`encoding='utf-8-sig'`) and run:
```python
import subprocess, tempfile
ps_script = '''
$ws = New-Object -ComObject WScript.Shell
$sc = $ws.CreateShortcut("C:\\Users\\用户\\Desktop\\AppName.lnk")
$sc.TargetPath = "D:\\path\\to\\exe"
$sc.WorkingDirectory = "D:\\path\\to\\dist"
$sc.Save()
'''
ps_path = os.path.join(tempfile.gettempdir(), 'mklnk.ps1')
with open(ps_path, 'w', encoding='utf-8-sig') as f:
    f.write(ps_script)
subprocess.run(['powershell.exe', '-ExecutionPolicy', 'Bypass', '-File', ps_path])
os.remove(ps_path)
```

## Pitfalls

- **SQLite row factory**: Always set `conn.row_factory = sqlite3.Row` so query results are dict-like (accessible by column name, not just index).
- **utf-8 encoding**: All source files must start with `# -*- coding: utf-8 -*-`. Python on Windows may default to gbk/cp936.
- **PySide6 imports**: Use `from PySide6.QtWidgets import ...` — NOT `from PyQt5` or `from PySide2`.
- **QThread warning**: Long-running operations (API calls, file processing) will freeze the GUI. For QTimer solutions: `QTimer.singleShot(100, callback)` defers execution to the event loop, preventing the freeze without threads.
- **Chinese in QSS**: Comments and color names with Chinese chars work fine in QSS files, but ensure the file is saved with UTF-8 BOM or loaded with explicit encoding.
- **PyInstaller + hidden imports**: Reportlab, python-docx, and your own package modules often need explicit `--hidden-import` flags. If the exe crashes on startup with `ModuleNotFoundError`, that's the cause.
- **PyInstaller + cross-module imports (`__init__.py` trap)**: If a function is defined in `database/__init__.py` but imported in `panel_settings.py` via `from database.db_operations import get_db_path`, the exe will crash with `ImportError: cannot import name 'get_db_path'` — because `db_operations.py` itself doesn't define or re-export that name. **Fix**: Either (a) import from `database` directly (`from database import get_db_path`), or (b) re-export it in `db_operations.py` via `from . import get_connection, get_db_path`. Option (b) is preferred when multiple panels already import from `db_operations`. Run `python -c "from database.db_operations import get_db_path"` to verify BEFORE packaging.
💡 检查 Python 版本，如果缺失则指导安装，而不是报错终止。✅
- **PyInstaller size**: A basic PySide6 app packs to ~50-60MB. This is normal — PySide6 itself is ~40MB.
- **After rebuilding exe**: The exe is overwritten at `dist/AppName/AppName.exe`. Any existing desktop shortcut pointing to the old exe remains valid only if the path didn't change. If the project was moved to a different drive, the shortcut must be recreated (see "Moving" section above).
- **PowerShell inline command encoding**: Never use PowerShell inline `-Command "..."` with Chinese characters in path strings — it will fail with `ParserError` on multi-byte characters. Use a temporary `.vbs` file with `cscript` or a `.ps1` file with `utf-8-sig` encoding instead.

## Reference

`references/kaogong-app-example.md` — Full build reference for the 考公错题管理 desktop app (concrete example of this skill in action: requirements, schema, AI prompt design, shortcut creation with Chinese paths, drive migration).
