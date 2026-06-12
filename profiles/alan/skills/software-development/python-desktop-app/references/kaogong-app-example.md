# 考公错题管理桌面软件 — Build Reference

Full requirements document and implementation of a Windows desktop app for managing civil service exam wrong answers. See session logs for the complete conversation.

## Key Design Decisions

- **Platform**: Windows desktop, single-user, local-only
- **UI**: PySide6 single-window with left sidebar navigation + right QStackedWidget
- **Database**: SQLite stored at user-specified path (D:\考公错题管理\data\kaogong.db)
- **PDF**: Text-layer only (PyMuPDF), no OCR needed — user confirmed PDFs are selectable text
- **AI**: DeepSeek API for question structuring + knowledge point classification
- **Packaging**: PyInstaller single-folder exe (~53MB)
- **Navigation**: 7 panels in QStackedWidget: Papers, Input, Browser, Stats, Export, Knowledge, Settings

## Database Schema

Four tables: `papers`, `questions`, `knowledge_points`, `settings`. Questions store options as JSON text, subjects/knowledge points as plain text strings.

## AI Integration Pattern

- Prompt includes a strict JSON output schema
- Knowledge point whitelist is embedded in the prompt as allowed values
- Temperature=0.1 for consistent structured output
- `_extract_json()` function handles ```json code blocks and bare `{}` from API responses

## Shortcut Creation on Windows with Chinese Paths

Verified working approach for creating `.lnk` files targeting paths containing Chinese characters:

1. Write VBS script to temp directory
2. Run via `cscript //nologo temp.vbs`
3. Delete temp file

Do NOT use PowerShell inline `-Command` mode — it fails with Chinese characters.

## Moving an App Project Between Drives

Steps taken when moving from C:\Users\郑\Desktop\ to D:\:

1. Copy entire project folder
2. Update `main.py` database path constant
3. Rebuild with PyInstaller (old exe won't reflect the path change)
4. Recreate desktop shortcut pointing to new exe
5. Delete old project folder from original location

## Deliverables Created

| Item | Path |
|------|------|
| Source code | `D:\考公错题管理\` |
| Packaged exe | `D:\考公错题管理\dist\考公错题管理\考公错题管理.exe` |
| Database | `D:\考公错题管理\data\kaogong.db` (auto-created on first run) |
| Desktop shortcut | `C:\Users\郑\Desktop\考公错题管理.lnk` |
