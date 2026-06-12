# User Preferences (Chinese Windows 10 User — 郑/ZZ)

## Communication Style

- **Language:** Chinese (Simplified). All responses to the user should be in Chinese.
- **Tone:** Direct and efficient. Prefers short, actionable responses over explanations.
- **Correction style:** "停" (stop) or "忘掉" (forget) to abort approach. Honor immediately.
- **Step-by-step (default):** Report output after each step, do NOT jump ahead.
- **"一口气完成" (one breath):** Proceed with all remaining steps without pausing.
- **"先分析一下需求":** Analyze requirements conceptually before executing.
- **Frustration tolerance:** If something fails twice, switch approaches entirely.
- **Desktop cleanliness:** Do NOT leave extra files on the desktop.
- **Model:** Prefers DeepSeek Chat (current model). Ask twice before switching.

## Technical Environment

- **OS:** Windows 10, user "郑" (Chinese characters in username path: C:\Users\郑\)
- **Shell (inside Hermes):** git-bash (MSYS2), NOT PowerShell or cmd
- **Python (Hermes venv):** C:\Users\郑\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe
- **Package manager:** `uv pip install` (venv-only, `pip` also available)
- **Path to Hermes CLI:** ~/AppData/Local/hermes/hermes-agent/venv/Scripts/hermes.exe
- **Home:** C:\Users\郑
- **HERMES_HOME:** C:\Users\郑\AppData\Local\hermes

## Hermes Desktop GUI Pitfalls (Windows)

> Desktop 小z app has been deleted per user request. The below is preserved for reference.

### v3 One-Shot Engine (only stable approach on Windows)

- `hermes --quiet` does NOT exist. Correct flag: `hermes chat -Q`.
- Chinese text to stdin PIPE causes `OSError: [Errno 22]`. Always use `-q <msg>` CLI arg.
- Add `--ignore-rules` flag for 2-3x faster startup.
- Timeout: 180s minimum (complex tool-call queries can hit ~120s).
- 10s button safety valve when disabling send button.
- `CREATE_NO_WINDOW` flag for child process.

### CustomTkinter quirks (Windows 10)

- CTkLabel `corner_radius` causes `bad screen distance` on 5.2.2. Use Frame+Label composite.
- CTkTextbox `tag_config` font raises AttributeError. Font only set in constructor.
- CTkFont requires keyword args: `ctk.CTkFont(size=13, weight='bold')`.
- ANSI escape stripping: `re.sub(r'\x1b\[[0-9;]*[a-zA-Z]', '', txt)`.
- Also strip window title escape: `re.sub(r'\x1b\]0;.*?\x07', '', txt)`.

### Window appearance issues

- **pystray DEPRECATED on Windows** — can silently hide windows without rendering tray icon. Use `root.iconify()` (minimize to taskbar) instead.
- **Orphaned processes block new launches:** Check `tasklist //FI "IMAGENAME eq python.exe" //V` (git-bash needs `//` not `/` for flags). Kill with `taskkill //F //PID ...`.
- **Force window to front:** `-topmost True` + `update_idletasks()` + `deiconify()` + `lift()` + `focus_force()`, release after 3s.
- **Use `pythonw.exe`** in launcher bat, not `python.exe`, to avoid console window.

## Other Projects

- **Evolution Dashboard:** HTML at `~/hermes-evolution.html`, daily cron job (09:00, name: 进化档案每日更新, job_id: c956e508bf0d)
- **Update script:** `~/AppData/Local/hermes/scripts/update_evolution.py` (Python data-collection, no agent mode)
