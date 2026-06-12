# Desktop App Patterns — Archived Project Reference

> **Note:** The original 考公错题管理 project was archived/deleted by the user.  
> The patterns below are preserved as general-purpose lessons from that build.

This file captures reusable design patterns from the 考公错题管理 Windows desktop app build.  
The project itself no longer exists, but the techniques are applicable to any PySide6 desktop app.

## Key Design Decisions (通用参考)

### Platform & Stack
- **Platform**: Windows desktop, single-user, local-only
- **UI**: PySide6 single-window with left sidebar navigation + right QStackedWidget  
  (or qfluentwidgets FluentWindow for Win11 native look)
- **Database**: SQLite local, path configurable via `set_db_path()` in main.py
- **PDF**: Text-layer only (PyMuPDF), no OCR — confirm with user that PDFs are selectable text
- **AI**: DeepSeek API (or any OpenAI-compatible) for structured JSON output
- **Packaging**: PyInstaller single-folder exe (~50-70MB for PySide6, ~150-200MB for qfluentwidgets)

### Navigation Patterns
- 7-panel QStackedWidget layout: Papers, Input, Browser, Stats, Export, Knowledge, Settings
- Each panel is a standalone `QWidget` with `setup_ui()` + `load_data()` methods
- Navigation via checkable `QPushButton` sidebar (hand-written QSS) or `FluentWindow.addSubInterface()` (qfluentwidgets)

## Database Schema Templates

### Papers Table
```sql
CREATE TABLE papers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    pdf_path TEXT,
    total_questions INTEGER DEFAULT 0,
    imported_date TEXT DEFAULT (datetime('now','localtime'))
);
```

### Questions Table
```sql
CREATE TABLE questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id INTEGER,
    question_no TEXT,
    stem TEXT,
    options TEXT,  -- JSON array via json.dumps
    correct_answer TEXT,
    my_answer TEXT,
    subject TEXT DEFAULT '未归类',
    knowledge_point TEXT DEFAULT '未归类',
    my_analysis TEXT,
    ai_comment TEXT,
    original_text TEXT,
    review_count INTEGER DEFAULT 0,
    created_date TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (paper_id) REFERENCES papers(id) ON DELETE CASCADE
);
```

## AI Integration Pattern

```python
# Prompt includes strict JSON output schema
# Knowledge point whitelist embedded in prompt
# Temperature=0.1 for consistent structured output
# _extract_json() handles ```json blocks and bare {} from API responses
```

See the full `pyside6-desktop-app` skill's AI section for the complete pattern.

## Shortcut Creation on Windows (Chinese-safe)

**Do NOT use PowerShell inline `-Command` mode** — fails with Chinese characters.

**Verified approach:** Python script → utf-8-sig `.ps1` file → `powershell -File`:
```python
import os
desktop = os.path.join(os.path.expanduser("~"), "Desktop")
ps_script = f'''
$ws = New-Object -ComObject WScript.Shell
$s = $ws.CreateShortcut("{desktop}\\AppName.lnk")
$s.TargetPath = "D:\\path\\to\\app.exe"
$s.WorkingDirectory = "D:\\path\\to\\dist"
$s.Save()
'''
ps_file = os.path.join(tempfile.gettempdir(), "_mklnk.ps1")
with open(ps_file, 'w', encoding='utf-8-sig') as f:
    f.write(ps_script)
os.system(f'powershell -ExecutionPolicy Bypass -File "{ps_file}" 2>&1')
os.remove(ps_file)
```
