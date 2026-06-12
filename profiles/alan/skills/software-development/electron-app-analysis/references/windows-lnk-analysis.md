# Windows .lnk Shortcut Analysis

## Problem

Electron apps on Windows are often installed in custom locations, and the only trace is a `.lnk` shortcut on the desktop or start menu. The `.lnk` file is a binary Shell Link format — reading it with `cat` or `read_file` shows gibberish.

## Quick Method: Extract ASCII Strings

The `.lnk` file embeds the **target path** as a plain ASCII/UTF-16 string somewhere in the binary. This works reliably for finding install paths:

```python
import re
with open(r'C:\Users\<user>\Desktop\AppName.lnk', 'rb') as f:
    data = f.read()

# Find all printable ASCII strings (4+ chars)
strings = re.findall(b'[\x20-\x7e]{4,}', data)
for s in strings:
    print(s.decode('ascii', errors='replace'))
```

**Typical output includes:**
- Drive letter + path: `D:\\AppName\\App.exe`
- Working directory: `D:\\AppName`
- The executable name: `AppName.exe`
- A `Data` directory reference

Once you have the path, verify it:
```bash
ls -la "/d/AppName/"
```

## Alternative: PowerShell

```powershell
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut("C:\Users\<user>\Desktop\AppName.lnk")
Write-Output "Target: $($shortcut.TargetPath)"
Write-Output "Args: $($shortcut.Arguments)"
Write-Output "WorkingDir: $($shortcut.WorkingDirectory)"
```

(Only works in PowerShell, not git-bash — use python method above for cross-shell compatibility.)

## Why This Matters for Electron Apps

Many desktop apps on Windows install to custom non-standard paths:
- `D:\AppName\` (common for portable installs)
- `C:\Users\<user>\AppData\Local\AppName\` (per-user installs)
- `C:\Program Files\Publisher\AppName\`

The Roaming/AppData directory (e.g., `C:\Users\<user>\AppData\Roaming\AppName\`) is often **data** — not the install. The shortcut `.lnk` is the most reliable way to find the actual binary location.
