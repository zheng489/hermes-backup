# Third-Party Desktop App Troubleshooting (Windows)

## hermes-desktop (Electron portable exe) — "双击没反应"

### Symptoms
- Double-click the `.exe` → nothing visible happens
- No error dialog, no window appears
- Running from terminal gives exit code 2 (`ERROR_FILE_NOT_FOUND` equivalent in Electron)
- No process stays running after double-click

### Diagnostic Steps

1. **Check the shortcut's target** — the .lnk may be broken (empty TargetPath):
   ```
   # Read lnk target via PowerShell:
   $shell = New-Object -ComObject WScript.Shell
   $lnk = $shell.CreateShortcut("C:\Users\<user>\Desktop\Hermes Desktop.lnk")
   $lnk.TargetPath
   ```

2. **Verify the exe is the real file** — confirm the file is at the target path and is the
   correct size (~128MB for v0.5.6 portable):
   ```
   ls -la "D:\HermesDesktop\hermes-desktop-portable.exe"
   ```

3. **Run from terminal to catch exit code**:
   ```
   "D:\HermesDesktop\hermes-desktop-portable.exe"
   # Check $? in PowerShell or ERRORLEVEL in cmd
   ```

### Common Causes & Fixes

#### 1. SmartScreen Zone Block (Most Common on Chinese Windows 10)
Unicode-enabled Windows 10 systems frequently block downloaded unsigned executables
without showing a warning dialog.

**Fix:** Right-click the `.exe` → **Properties** → if there's a security message at the
bottom saying "This file came from another computer and might be blocked", check
**"Unblock"** → Apply → OK. Then double-click again.

#### 2. SmartScreen Silent Denial
Even after unblocking, SmartScreen may run the exe's initial reputation check silently
and terminate it without UI.

**Fix:** Right-click → **Run as administrator**. Or go to Windows Security → App &
browser control → Check apps and files → set to "Off" (temporarily for testing), then
try again.

#### 3. Third-Party Antivirus (NOD32, Huorong, 360, Tencent PC Manager)
Many Chinese antivirus tools silently kill Electron apps because they pack resources
inside the exe in ways that look suspicious to heuristic scanners.

**Fix:** Check antivirus logs for blocked processes. Add an exclusion for
`D:\HermesDesktop\` or the specific `.exe`.

#### 4. Missing VC++ Redistributable
Electron apps built with certain toolchains require the Visual C++ runtime:

**Fix:** Install the latest VC++ redistributable:
https://aka.ms/vs/17/release/vc_redist.x64.exe

#### 5. Corrupted Download
The file passes basic inspection (PE header looks OK) but the internal app.asar
is corrupted from an interrupted download.

**Fix:** Delete and re-download from GitHub Releases. On slow/Chinese networks the
download may silently fail — verify the final `.exe` size matches the GitHub release
page exactly (e.g. 128,692 KB = ~125.7 MB for v0.5.6-portable.exe).

### Alternative: Use CC Switch Instead

If hermes-desktop continues to fail, CC Switch (already installed at
`D:\CC Switch\cc-switch.exe`) supports Hermes Agent and is more mature:
- Tauri-based (lighter than Electron, fewer runtime issues)
- 91K stars vs 10K
- Better autoupdate mechanism
- Same SmartScreen situation but more actively maintained

### Third-Party App Quick Reference

| App | Exe Path (this user) | Version | Status |
|-----|----------------------|---------|--------|
| hermes-desktop | `D:\HermesDesktop\hermes-desktop-portable.exe` | v0.5.6 | ❌ Double-click no response |
| CC Switch | `D:\CC Switch\cc-switch.exe` | v3.16.1 | ✅ Installed, untested |
