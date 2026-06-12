---
name: hermes-desktop-gui
description: "Build native Windows desktop GUI frontends for Hermes Agent using Python (customtkinter/tkinter) — persistent chat windows that wrap the Hermes CLI via subprocess.run one-shot queries (NOT PIPE). v3 One-Shot is the only stable architecture on Windows."
version: 3.4.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, desktop, gui, windows, customtkinter, chat]
    related_skills: [hermes-agent, hermes-evolution-dashboard]
---

# Hermes Desktop GUI

> **Status update (June 2026):** The original "小z" desktop app built for this user has been deleted. The user then attempted WeChat (failed — QR login confirmation was missed), evaluated DingTalk (declined — enterprise org required), and is currently setting up QQ Bot. See `references/user-platform-journey.md` for the full platform-adventure timeline and lessons learned.

## Third-Party Desktop Apps (Pre-Built)

If the user doesn't want to build a GUI themselves, two pre-built desktop apps exist:

| App | Stars | Language | Scope | Download |
|-----|-------|----------|-------|----------|
| **CC Switch** | ~91K | Rust (Tauri) | All-in-One: Claude Code, Codex, Gemini CLI, Hermes Agent, etc. | [github.com/farion1231/cc-switch](https://github.com/farion1231/cc-switch) → Releases → Windows.msi or -Portable.zip |
| **hermes-desktop** | ~10K | TypeScript (Electron) | Hermes Agent only | [github.com/fathah/hermes-desktop](https://github.com/fathah/hermes-desktop) → Releases or [hermesagents.cc](https://hermesagents.cc/) |

**When to recommend each:**
- User wants a **Hermes-only** GUI → `hermes-desktop` (lighter, focused)
- User wants an **all-in-one launcher** for multiple AI CLIs → `CC Switch` (more stars, more mature, Tauri = lighter than Electron)
- User wants to **build a custom chat window** → keep reading this skill

### Installation Notes for Windows

1. **Choose portable over installer** — the portable `.exe` lives on any drive (D:\, E:\, USB stick), runs without admin, and avoids C:\ entirely.
2. **Slow download on some networks** — GitHub Releases can be ~20-50KB/s from some Chinese ISPs. See `references/github-releases-download-notes.md` for download troubleshooting.
3. **Hard rule: never install to C:\** — This user strictly forbids C: drive installation. Default to `D:\<AppName>\` or the user's specified custom path.

See `references/third-party-desktop-apps.md` for detailed feature comparison, download links, and install notes.
See `references/download-corruption-diagnosis.md` for diagnosing "exe won't launch" (exit code 2) caused by corrupted GitHub downloads.
See `references/third-party-troubleshooting.md` for when a third-party app "double-click does nothing" on Windows (SmartScreen, antivirus, VC++ runtime, or corrupted download fixes).

## Overview (Building Your Own GUI)

Build a native Windows desktop chat window that wraps Hermes CLI. The user double-clicks, gets a dark-themed dialog box, types tasks, and Hermes executes them autonomously. No browser, no WSL, no external server required.

Two architecture modes:

| Mode | Approach | Latency | Context | Best For |
|------|----------|---------|---------|----------|
| **v3 One-Shot** (RECOMMENDED) | `hermes chat -q "msg" -Q` via subprocess.run per query | ~7-120s/msg | None (fresh each time) | Windows with Chinese users, stable production |
| **v2 Persistent PIPE** (BROKEN on Windows) | `hermes --quiet` via stdin/stdout pipes | ~200ms/msg | Full conversation | DEPRECATED — see pitfalls below |

**v3 (One-Shot) is the ONLY reliably working approach on Windows.** See Pitfalls for why v2 (PIPE mode) is broken.

### v3+ Recommended flags

For faster startup, always add `--ignore-rules`:

```python
# Simple query: ~7s
# Complex query (tool calls): ~10-120s
result = subprocess.run(
    [HERMES, 'chat', '-q', msg, '-Q', '--ignore-rules'],
    capture_output=True, text=True, cwd=HOME,
    timeout=180,  # NOT 120 — complex tool-call requests can take ~120s
    creationflags=subprocess.CREATE_NO_WINDOW,
)
```

Without `--ignore-rules`, even simple queries take ~5-7s on the first call but complex tool-using queries can spike to 116s+.

## When to Use

- User wants a desktop chat window (like 元宝/WeChat) instead of terminal or browser
- User says "桌面上一个对话框", "像元宝那样", "始终留在桌面上"
- User rejects terminal UI as "太难看了" (too ugly)
- Building a persistent Hermes frontend for Windows

## Prerequisites

```bash
# Install into the Hermes venv (not system Python)
uv pip install customtkinter pillow pystray
```

Check: `python -c "import customtkinter; print('OK')"` must succeed.

## Architecture (v3 — One-Shot per Query, RECOMMENDED)

```
┌─────────────────────────────────────────┐
│  CustomTkinter Chat Window              │
│  ┌──────────────────────────────────┐   │
│  │  Custom Title Bar (drag + btns)  │   │
│  └──────────────────────────────────┘   │
│  ┌───┬──────────────────────────────┐   │
│  │ S │  Chat Area (scrollable)      │   │
│  │ i │ ┌─ Bubble (user) ─────────┐ │   │
│  │ d │ │ 深紫圆角框·右对齐      │ │   │
│  │ e │ └─────────────────────────┘ │   │
│  │ b │ ┌─ Bubble (AI) ──────────┐ │   │
│  │ a │ │ 深蓝圆角框·左对齐      │ │   │
│  │ r │ └─────────────────────────┘ │   │
│  │   │                             │   │
│  └───┴──────────────────────────────┘   │
│  ┌──────────────────────────────────┐   │
│  │  Input box + [ 发送 ] button    │   │
│  └──────────────────────────────────┘   │
└─────────────────────────────────────────┘
          ↕ subprocess.run per message
┌─────────────────────────────────────────┐
│  Hermes CLI (short-lived each time)      │
│  $ hermes chat -q "user message" -Q     │
│  stdout: full response                   │
│  stderr: session_id                      │
│  Timeout: 180s                           │
│  CREATE_NO_WINDOW flag                   │
│  ANSI codes stripped before display      │
└─────────────────────────────────────────┘
```

## Architecture (v2 — Persistent PIPE, DEPRECATED)

```
┌─────────────────────────────────────────┐
│  CustomTkinter v2 Chat Window          │
│  ┌──────────────────────────────────┐   │
│  │  Custom Title Bar (drag + btns)  │   │
│  │  ✦ 小z · AI 助手    ● 在线 ─ ✕│   │
│  └──────────────────────────────────┘   │
│  ┌───┬──────────────────────────────┐   │
│  │ S │  Chat Area (scrollable)      │   │
│  │ i │ ┌─ Bubble (user) ─────────┐ │   │
│  │ d │ │ 深紫圆角框·右对齐      │ │   │
│  │ e │ └─────────────────────────┘ │   │
│  │ b │ ┌─ Bubble (AI) ──────────┐ │   │
│  │ a │ │ 深蓝圆角框·左对齐      │ │   │
│  │ r │ └─────────────────────────┘ │   │
│  │   │                             │   │
│  └───┴──────────────────────────────┘   │
│  ┌──────────────────────────────────┐   │
│  │  Input box + [ 发送 ] button    │   │
│  └──────────────────────────────────┘   │
└─────────────────────────────────────────┘
          ↕ persistent subprocess PIPE
┌─────────────────────────────────────────┐
│  Hermes CLI (persistent)                │
│  $ hermes --quiet                       │
│  stdin: utf-8 bytes + \\n               │
│  stdout: byte-by-byte reader, line-buf  │
│  ANSI codes stripped before display     │
│  CREATE_NO_WINDOW flag                  │
│  Reader + Emitter threads               │
└─────────────────────────────────────────┘
```

## Key Pitfalls

### 0. CRITICAL: `--quiet` flag does NOT exist; use `chat -Q`

Hermes CLI does NOT have a `--quiet` flag:
```
$ hermes --quiet
hermes: error: unrecognized arguments: --quiet
```

The correct flag is `chat -Q` (short for `--quiet` in the `chat` subcommand):
```
$ hermes chat -Q     ← correct
$ hermes --quiet     ← WRONG, will fail immediately
```

**Consequence for v2 Persistent PIPE architecture:** The PIPE mode (`hermes --quiet`) is completely broken. Starting a subprocess with `--quiet` causes immediate exit. The process never enters an interactive loop, so `stdin.write()` fails with `OSError: [Errno 22] Invalid argument`.

### 0b. Windows PIPE stdin cannot handle Chinese text

Even if the flag issue were fixed, writing Chinese bytes to stdin via PIPE causes:
```python
proc.stdin.write(('你好\n').encode('utf-8'))   # ❌ OSError: [Errno 22] Invalid argument
```
English-only ASCII text works fine (`b'hello\n'` ✅).

**Root cause:** Windows pipe write synchronization with child process's stdin reader. The child hasn't finished startup (banner output) by the time the parent writes, and the pipe buffer isn't in the right state for multi-byte UTF-8 writes. Timing tricks (sleep, drain loops) don't fix it reliably.

**Solution:** Use v3 One-Shot mode entirely — `subprocess.run([HERMES, 'chat', '-q', msg, '-Q'], ...)` which passes the query as a CLI argument, not through stdin.

### 1. CTkLabel `corner_radius` → `bad screen distance` on customtkinter 5.2.2

On customtkinter 5.2.2 (Windows), passing `corner_radius` to `CTkLabel` causes:
```
_tkinter.TclError: bad screen distance "6 6"
```

**Root cause:** `CTkLabel.__init__` forwards extra kwargs to tkinter's `Label.configure()`, which doesn't accept `corner_radius`. Fixed in later versions.

**Workaround — use CTkFrame (rounded) + CTkLabel (text) composite:**

```python
# BUGGY on 5.2.2:
label = ctk.CTkLabel(parent, text="hello", fg_color="#xxx", corner_radius=14)

# WORKING:
bubble = ctk.CTkFrame(parent, fg_color="#xxx", corner_radius=14)
label = ctk.CTkLabel(bubble, text="hello", text_color="white")
label.pack(padx=14, pady=(6, 6))
bubble.pack()
```

### 2. CTkTextbox `tag_config` does NOT support `font`

```python
# WRONG — raises AttributeError:
self.chat.tag_config("tag", foreground="#fff", font=ctk.CTkFont(size=12))

# RIGHT — only color/background:
self.chat.tag_config("tag", foreground="#fff")
```

Set font on the CTkTextbox constructor instead: `ctk.CTkTextbox(..., font=ctk.CTkFont(size=13))`.

### 3. CTkFont uses keyword-only parameters

```python
# WRONG — first positional arg is treated as 'family' string, not 'size':
wrong = ctk.CTkFont(17, 'bold')   # TypeError: bad operand type for abs(): 'str'

# RIGHT — keyword arguments:
right = ctk.CTkFont(size=17, weight='bold')
```

### 4. Background thread safety for UI updates

Hermes output arrives on a background thread. Always use `root.after(0, callback)`:

```python
def _incoming(self, text):
    self.root.after(0, lambda: self._append_bubble('ai', text))
```

### 5. CREATE_NO_WINDOW flag (Windows)

Prevents a console window for the child Hermes process:

```python
subprocess.Popen(
    [HERMES, '--quiet'],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE,
    creationflags=subprocess.CREATE_NO_WINDOW,
)
```

### 6. ANSI escape stripping

Hermes `--quiet` mode still outputs some ANSI color codes:

```python
txt = re.sub(r'\x1b\[[0-9;]*[a-zA-Z]', '', txt)
txt = txt.replace('\r', '').strip()
if not txt or len(txt) < 2: return None
```

### 7. pystray can cause silent window disappearance on Windows

`pystray` on Windows can silently hide the window without making its tray icon visible. The window calls `root.withdraw()` and spawns `pystray.run()` in a thread, but if the tray icon fails to render (no visible error — the thread just exits), the window is gone with no way to restore it.

**Resolution:** Do NOT use pystray for minimize-to-tray. Instead:
- Use `root.iconify()` to minimize to the Windows taskbar (user sees the app in the taskbar and can click to restore)
- Add a minimize button (─) that calls `iconify()`
- Add a sidebar button (🪟) for toggle-minimize: check `root.state() == 'iconic'`
- The close button (✕) should call `root.destroy()` + `os._exit(0)` for clean exit

If system tray is truly needed, implement it via Windows native Tk API (`root.iconbitmap` or `taskbar` protocol) instead of pystray.

### 8. Window fails to appear on first launch (Windows)

If a `overrideredirect(True)` window doesn't appear when the user double-clicks:

1. **Check for orphaned processes** — Python processes from a previous launch may be running but `withdraw()`-ed by pystray, blocking the new one:
   ```
   # Check all python processes
   tasklist //FI "IMAGENAME eq python.exe" //V
   # Check pythonw (no-console) processes
   tasklist //FI "IMAGENAME eq pythonw.exe" //V
   # Check by window title
   tasklist //FI "WINDOWTITLE eq 小z" //V
   ```
   Kill orphaned processes:
   ```
   taskkill //F //PID <pid1> //PID <pid2>
   ```
   On git-bash, use `//FI` and `//F` style flags (not `/FI` or `-FI`) because MSYS2 translates single `/` to POSIX paths. `//` bypasses the translation.

2. **Force window to front at startup:**
   ```python
   self.root.attributes('-topmost', True)    # Force above all windows
   self.root.update_idletasks()
   self.root.deiconify()
   self.root.lift()
   self.root.focus_force()
   self.root.after(3000, lambda: self.root.attributes('-topmost', False))  # Release after 3s
   ```

3. **Use `pythonw.exe` in the bat launcher,** not `python.exe` — avoids the lingering console window that may confuse `overrideredirect` rendering:
   ```bat
   @echo off
   cd /d "%~dp0"
   start "" /b "%USERPROFILE%\AppData\Local\hermes\hermes-agent\venv\Scripts\pythonw.exe" "%~dp0小z.py"
   exit
   ```

4. **Test UI components in isolation** to find where the hang occurs:
   ```python
   # Step-by-step: is it CTk init? Overrideredirect? Alpha? Title bar? Scroll area?
   ctk.set_appearance_mode('dark')
   root = ctk.CTk()
   root.overrideredirect(True)
   root.attributes('-alpha', 0.96)
   # ... build one component at a time, add print() between each
   root.after(3000, root.destroy)
   root.mainloop()
   ```

### 10. Orphaned Python processes silently block new windows (Windows)

When the user double-clicks the launcher and nothing happens, check for orphaned Python processes from a previous session. These are especially common when `pystray` was used for minimize-to-tray — the window calls `withdraw()` but the tray icon may not render, leaving an invisible but running process that blocks a new instance.

**Diagnosis on git-bash (MSYS2):**

Use `//FI` (double-slash) style flags because MSYS2 translates single `/` to POSIX paths:

```bash
# Check python.exe processes
tasklist //FI "IMAGENAME eq python.exe" //V

# Check pythonw.exe (no-console) processes  
tasklist //FI "IMAGENAME eq pythonw.exe" //V

# Check by window title (Chinese works)
tasklist //FI "WINDOWTITLE eq 小z" //V
```

Single-slash `/FI` will produce `无效参数/选项` on git-bash.

**Cleanup:**

```bash
taskkill //F //PID <pid1> //PID <pid2>
```

**Prevention:** Add a process check at startup before creating the GUI window.

### 11. Launcher encoding (Chinese Windows 10)

On Windows 10 with Chinese usernames (e.g. `C:\Users\郑\`), `.bat` files with Chinese chars produce garbled `%~dp0` expansions. Use VBScript instead — written via Python, NOT git-bash tools.

**The `\v` pitfall (CRITICAL):** Python interprets `\v` as vertical tab (`\x0b`). Windows paths like `...\venv\...` become `...\x0benv\...` in regular strings. Always use **raw strings** `r'...'` for paths containing `\v`:

```python
# WRONG — \v becomes \x0b:
wrong = '"C:\\Users\\...\\venv\\Scripts\\python.exe"'

# RIGHT — raw string:
right = r'"C:\Users\...\venv\Scripts\python.exe"'
```

## Implementation: v3 Engine (One-Shot per Query)

```python
import subprocess, re, threading, time

class Engine:
    """
    Each user message spawns a fresh `hermes chat -q <msg> -Q` subprocess.
    No PIPE mode, no stdin — query passed as CLI argument.
    Asynchronous via daemon thread with callbacks.

    Recommended flags:
      -Q              quiet mode (suppress banner/spinner)
      --ignore-rules  skip config loading, ~2-3x faster startup

    Timeout: 180s (not 120s — complex tool-call requests can reach ~120s)
    """
    def __init__(self, on_response, on_error, on_busy):
        self.on_response = on_response
        self.on_error = on_error
        self.on_busy = on_busy
        self.busy = False

    def ask(self, msg: str):
        if self.busy:
            self.on_error('Still processing previous message')
            return
        self.busy = True
        self.on_busy(True)
        threading.Thread(target=self._run, args=(msg,), daemon=True).start()

    def _run(self, msg):
        try:
            result = subprocess.run(
                [HERMES, 'chat', '-q', msg, '-Q', '--ignore-rules'],
                capture_output=True, text=True, cwd=HOME,
                timeout=180,  # Longer timeout for complex tool-using queries
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            out = self._clean(result.stdout)
            if result.returncode != 0:
                self.on_error(f'Hermes error ({result.returncode})')
            elif not out:
                self.on_error('Empty response')
            else:
                self.on_response(out.strip())
        except subprocess.TimeoutExpired:
            self.on_error('Timed out (180s)')
        except Exception as e:
            self.on_error(f'Error: {e}')
        finally:
            self.busy = False
            try:
                self.on_busy(False)
            except:
                pass

    def _clean(self, txt):
        txt = re.sub(r'\x1b\[[0-9;]*[a-zA-Z]', '', txt)
        txt = re.sub(r'\x1b\]0;.*?\x07', '', txt)  # title escape sequences
        txt = txt.replace('\r', '').strip()
        return txt

    def stop(self):
        pass  # No persistent process to clean up
```

### Button Safety Valve (CRITICAL)

Always add a 10-second safety valve when disabling the send button. Without this, if the subprocess.run thread crashes before calling `on_busy(False)`, the button stays disabled forever:

```python
def _send(self):
    # ... get message, clear input, show bubble ...
    self.btn.configure(state='disabled', text='⋯')
    self.root.update_idletasks()
    try:
        self.engine.ask(t)
    except Exception as e:
        self._bubble('sys', f'Error: {e}')
        self._reset_btn()

    # Safety valve: auto-recover button after 10s no matter what
    self.root.after(10000, self._reset_btn)

def _reset_btn(self):
    """Safe to call multiple times — only first call has any effect."""
    try:
        self.btn.configure(state='normal', text='发送')
    except:
        pass
```

### Error Logging

For debugging in production (GUI has no console), write errors to a file:

```python
except Exception as e:
    import traceback
    tb = traceback.format_exc()
    try:
        with open(str(DATA / 'error.log'), 'a', encoding='utf-8') as f:
            f.write(f'[{datetime.now()}]\n{tb}\n')
    except:
        pass
```

## Implementation: v2 Engine (Persistent PIPE — DEPRECATED, BROKEN on Windows)

**WARNING:** Do NOT use this on Windows with Chinese usernames or Chinese text. See Pitfalls 0 and 0b above. Preserved here only for reference/decompression of older codebases.

## v2 UI Patterns (CustomTkinter)

### Custom Title Bar (overrideredirect + drag)

```python
self.root.overrideredirect(True)
self.root.attributes('-alpha', 0.97)  # frosted glass

# Drag handler
def _start_drag(self, e):
    self._x = e.x_root - self.root.winfo_x()
    self._y = e.y_root - self.root.winfo_y()

def _do_drag(self, e):
    self.root.geometry(f'+{e.x_root - self._x}+{e.y_root - self._y}')
```

Bind to the title frame and any labels inside it.

### Chat Bubbles (Frame + Label composite)

```python
container = ctk.CTkFrame(scroll_frame, fg_color='transparent')
container.pack(fill='x', padx=14, pady=(4, 2))

# Header: role + timestamp
header = ctk.CTkFrame(container, fg_color='transparent', height=22)
header.pack(fill='x')

# Bubble
bubble = ctk.CTkFrame(container, fg_color=bg, corner_radius=14)
label = ctk.CTkLabel(bubble, text=text, font=ctk.CTkFont(13),
                     text_color='white', wraplength=bubble_w)
label.pack(padx=14, pady=(6, 6))
bubble.pack(anchor='e' if is_user else 'w', padx=(40,4) if is_user else (4,40))

# Auto-scroll
scroll_frame._parent_canvas.yview_moveto(1.0)
```

### Sidebar

A 60px-wide left sidebar with icon buttons:

```python
self.sidebar = ctk.CTkFrame(body, width=60, corner_radius=0, fg_color=C['bg2'])
self.sidebar.pack(side='left', fill='y')
sb_btn = dict(width=44, height=44, corner_radius=10,
              fg_color='transparent', hover_color=C['bg3'],
              font=ctk.CTkFont(18))
ctk.CTkButton(self.sidebar, text='🆕', **sb_btn, command=self._new_chat).pack(pady=(16,4))
```

### System Tray (pystray — DEPRECATED, see Pitfall 7)

**WARNING:** pystray can silently hide windows on Windows without making the tray icon visible. Prefer `root.iconify()` for minimize-to-taskbar instead. Preserved here only for reference/decompression of older codebases.

```python
import pystray
from PIL import Image, ImageDraw

def create_tray_icon():
    size = 64
    img = Image.new('RGBA', (size, size), (0,0,0,0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([2, 2, size-2, size-2], radius=14, fill=(124, 77, 255, 255))
    # Draw initial letter
    return img

class App:
    def _tray(self):
        menu = pystray.Menu(
            pystray.MenuItem('显示小z', self._show_from_tray, default=True),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem('退出', self._quit_tray),
        )
        self.tray = pystray.Icon('小z', create_tray_icon(), '小z', menu)

    def _hide_to_tray(self):
        self.root.withdraw()
        threading.Thread(target=self.tray.run, daemon=True).start()

    def _show_from_tray(self, icon=None, item=None):
        self.tray.stop()
        self.root.after(100, self.root.deiconify)
        self.root.after(200, self.root.lift)
```

### VBScript Launcher (for Chinese Windows paths)

Write via Python to avoid git-bash encoding corruption:

```python
lines = [
    'Set ws = CreateObject("Wscript.Shell")',
    'home = ws.ExpandEnvironmentStrings("USERPROFILE")',
    r'pythonExe = home & "\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe"',
    'ws.Run Chr(34) + pythonExe + Chr(34) + " 小z.py", 1, False',
]
content = '\r\n'.join(lines)  # CRLF required by VBScript
```

Verify with `od -A x -t x1z ~/Desktop/小z.vbs`:
- `0d 0a` = CRLF (not `5c 72 5c 6e`)
- `5c 76` = `\v` in paths (not `0b`)
- UTF-8 `郑` = `e9 84 93`

## File Layout (Desktop)

```
~/Desktop/
├── 小z.bat or 小z.vbs    ← Double-click launcher
├── 小z.py                  ← Python GUI app
└── .小z/                   ← Data directory (auto-created)
    ├── history.json
    └── icon.png
```

## Color Palette (Default v2)

```python
C = {
    'bg':          '#0f0f13',   # Deepest background
    'bg2':         '#16161d',   # Sidebar / title
    'bg3':         '#1c1c26',   # Input area
    'border':      '#2a2a38',
    'accent1':     '#7c4dff',   # Purple primary
    'accent2':     '#00bfa5',   # Teal accent
    'accent3':     '#448aff',   # Blue accent
    'text':        '#e8e8ed',
    'text2':       '#9e9eb0',
    'text3':       '#5a5a70',
    'bubble_user': '#2d1b69',   # User bubble bg
    'bubble_ai':   '#1a1a2e',   # AI bubble bg
    'green':       '#4ade80',   # Online status
    'red':         '#ff5252',   # Offline / close
}
```

## Verification Checklist

- [ ] `customtkinter`, `pillow`, `pystray` installed in Hermes venv
- [ ] `hermes chat -q "test" -Q` works from terminal (v3 engine base test)
- [ ] GUI window opens (double-click launcher)
- [ ] Enter sends message to Hermes; response displays in chat area
- [ ] ANSI codes stripped from output
- [ ] Custom title bar draggable
- [ ] Minimize → system tray (pystray)
- [ ] Tray icon click shows window
- [ ] Close button exits cleanly (no orphaned processes)
- [ ] Window resizable (min ~560x460)
- [ ] Status indicator visible (always green for v3 — no persistent connection)
