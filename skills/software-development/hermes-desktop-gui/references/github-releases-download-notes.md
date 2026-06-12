# GitHub Releases Slow Download Troubleshooting (Windows)

> Captured June 2026: downloading hermes-desktop-portable.exe (125.7MB) from
> github.com/fathah/hermes-desktop/releases on a Chinese Windows 10 PC with
> slow (~20-50KB/s) connection. Multiple methods tried and their results.

## Methods Tried

| Method | Result | Notes |
|--------|--------|-------|
| `curl -L -o file.exe URL` | TIMEOUT (300s, 600s) | ~40KB/s avg, 125MB needs 50min+; curl disconnects under 600s |
| `curl -C - -o file.exe URL` (resume) | Works but slow | Resumes partial downloads but same speed limit |
| `bitsadmin` / `Start-BitsTransfer` | `FileLoadException 0x80070020` | Fails if another process holds the file; also BITS has per-process limits |
| Python `urllib.request.urlopen()` | `WinError 10054` (remote host forced close) | Connection reset under sustained slow transfer |
| `aria2c` | Not installed | Would be ideal (multi-connection, auto-resume) if available |

## Recommendation

### Option A: Background curl with infinite retry

```bash
curl -L -C - -o /d/AppName/app.exe "DOWNLOAD_URL" \
  --retry 999 --retry-delay 30 --retry-max-time 7200 \
  --connect-timeout 30 --max-time 7200
```

Start this in background (Hermes `terminal(background=true, notify_on_complete=true)`) and let the user continue working. curl auto-resumes on disconnect.

### Option B: Ask user to download via browser

If all CLI methods fail, ask the user to download manually:
1. Open the Releases URL in Chrome/Edge
2. Download the portable `.exe`
3. Move/copy to `D:\HermesDesktop\`

Browser downloads are more resilient (Chrome/Edge have their own retry logic).

### Option C: Install aria2c for future use

aria2c supports multi-connection downloads, auto-resume, and is very stable on slow networks:

```bash
# Download aria2 portable
curl -L -o /tmp/aria2.zip "https://github.com/aria2/aria2/releases/download/release-1.37.0/aria2-1.37.0-win-64bit-build1.zip"
# Extract to a permanent location
unzip /tmp/aria2.zip -d /d/Tools/aria2/
# Add to PATH or use full path:
/d/Tools/aria2/aria2c.exe -x 4 -s 4 "DOWNLOAD_URL"
```

## General Tips for Windows + GitHub Downloads

1. **Portable > Installer** when the user forbids C: drive. Portable .exe can live on D:\ drive, no registry writes, no admin required.
2. **Check disk space first**: `df -h /d` before starting a 125MB+ download.
3. **Check for orphan processes**: If bitsadmin fails with `0x80070020` (file locked), check and kill lingering curl/python processes:
   ```powershell
   Get-Process | Where-Object { $_.ProcessName -match "curl|python|wget|aria" } | Stop-Process -Force
   ```
4. **curl vs Python urllib**: curl supports `-C -` (auto-resume on partial files). Python urllib also supports resume via `Range` header, but is more prone to `WinError 10054` on slow connections.
5. **File extension doesn't matter for portable EXEs** — a `.exe` file that's 40% downloaded is still executable once complete; it just won't run until the download finishes. Don't delete it prematurely.
