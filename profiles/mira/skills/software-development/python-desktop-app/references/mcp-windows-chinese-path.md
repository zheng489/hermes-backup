# MCP Server Registration on Windows with Chinese User Paths

## Problem

When registering an MCP server with `hermes mcp add` on Windows, if the Python interpreter path or script path contains Chinese characters (like `C:\Users\郑\...`), the command fails with:

```
WinError 2 — 系统找不到指定的文件
```

This happens because `hermes mcp add --command "python path\script.py"` tries to launch the command directly as a shell command. The Chinese characters in the path cause the Windows CreateProcess API to fail.

## Solution: Separated Form

Do NOT use the single-string form:

```bash
# ❌ FAILS with Chinese user paths
hermes mcp add my-server --command "python C:\Users\郑\AppData\Local\hermes\scripts\my_script.py"
```

Instead, use the **separated form** with `--command` for the executable and `--args` for the script path:

```bash
# ✅ WORKS
hermes mcp add <server-name> \
  --command "C:\Users\郑\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe" \
  --args "C:\Users\郑\AppData\Local\hermes\scripts\my_script.py"
```

## Why This Works

When `--command` and `--args` are supplied separately, Heremes constructs the command line using subprocess with proper argument quoting, bypassing the shell parsing that fails on Chinese paths. The Python executable path itself is fine (contains no spaces or special chars relative to the Chinese username), and the script path in `--args` is handled by Python's open() after the interpreter starts — at which point Unicode paths work normally.

## Key Points

- The **script itself** can safely reside under the Chinese-named user directory — it's opened by the Python interpreter, not by CreateProcess directly
- Only the **shell/command resolution** step fails with Unicode paths
- The Python **executable** should be the full absolute path to the venv's python.exe to avoid ambiguity
- After registration, run `hermes mcp test <name>` to verify, then `/reset` or start a new session for the MCP tools to appear
