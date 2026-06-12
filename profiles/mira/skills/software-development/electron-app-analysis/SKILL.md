---
name: electron-app-analysis
description: "Analyze Electron desktop apps for testing preparation — trace shortcuts, locate installs, extract asar bundles, inspect main/preload/renderer code, and determine whether features (license gating, premium features) are controlled locally or server-side."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [electron, reverse-engineering, desktop-apps, asar, software-analysis, testing]
    related_skills: [systematic-debugging, node-inspect-debugger]
---

# Electron App Analysis

## Overview

When you need to understand how an Electron desktop app implements its feature gating (license checks, pro/premium features, subscription validation), follow this systematic flow to determine whether the gating is **local** (modifiable in the app bundle) or **remote** (server-side, not bypassable locally).

This is intended for **legitimate testing and development purposes** — debugging staging builds, verifying feature flags, preparing test environments, or understanding an app's architecture.

## When to Use

- Testing a feature-flagged build before release
- Investigating whether a premium feature can be tested offline
- Understanding an app's architecture for debugging purposes
- Tracing what code runs on the client vs. the server
- Preparing a development/local test environment with all features enabled

## Quick-Check: Portable EXE Download Corruption (Windows)

Before deep-diving into asar extraction, verify the EXE itself is intact — especially if the user reports "double-click does nothing" or exit code 2.

### Signal: Exit Code 2 with Zero Output

An Electron portable EXE that exits immediately with code 2 and no console output (from terminal or background run) is almost always a **corrupted download** — not a code/config issue.

### Diagnosis

**Step 1: Check file size against GitHub release**

```bash
# Fetch release asset details
curl -sL https://api.github.com/repos/<owner>/<repo>/releases/latest | python -c "
import json, sys
d = json.load(sys.stdin)
for a in d.get('assets', []):
    if 'portable' in a['name'].lower():
        print(f\"Name: {a['name']}\")
        print(f\"Expected size: {a['size']:,} bytes\")
        print(f\"Download URL: {a['browser_download_url']}\")
"

# Compare with actual file
ls -la /path/to/app.exe
```

If the local file is **larger** than the GitHub asset, the download was appended with garbage data.

**Step 2: Verify NSIS archive integrity with 7-Zip**

Most Electron portable EXEs on Windows are **NSIS self-extracting archives** (not plain executables). 7-Zip can open them:

```bash
# List contents — check for warnings
7z l /path/to/app.exe
```

**Warning signs of corruption (exe won't run):**
- `WARNINGS: There are data after the end of archive` (with large Tail Size)
- `ERROR: Data Error : $PLUGINSDIR\\nsis7z.dll`
- `ERROR: Data Error : $PLUGINSDIR\\StdUtils.dll`
- `ERROR: Cannot open the file as [7z] archive` when extracting the inner 7z

**Clean output:** no warnings, all DLLs listed with proper compressed sizes.

**Step 3: Extract and verify inner 7z**

```bash
# Extract everything
7z x /path/to/app.exe -o/path/to/extract
# Then verify the app-64.7z inside
7z l /path/to/extract/\$PLUGINSDIR/app-64.7z
```

A clean extract shows `Everything is Ok`. The inner 7z lists Electron standard files: `chrome_*.pak`, `*.dll`, `icudtl.dat`, `resources/app.asar`, `v8_context_snapshot.bin`.

### Root Cause

GitHub Releases downloaded from Chinese ISPs can suffer **silent corruption** (data appended at end of file without truncation). The NSIS stub extracts its plugins from the start, but the overlay data corrupts the decompressor's CRC check.

Common pattern: local file is **~832KB larger** than the original GitHub asset (851968 bytes tail data appended).

### Fix

**Re-download** with curl:

```bash
curl -L -o /path/to/app.exe "https://github.com/<owner>/<repo>/releases/download/<tag>/<file>"
```

Then verify with `7z l` that no warnings appear. If curl is slow (<100KB/s as common for some ISPs to GitHub), let it run — 2-3 minutes is normal for a 128MB file.

## Investigation Flow

### Phase 1: Find the Install Location

**Start from the user's shortcut or start menu entry:**

```bash
# Windows — find shortcut targets
# Read .lnk file to extract target path
python -c "
import re
with open(r'C:\Users\<user>\Desktop\<app>.lnk', 'rb') as f:
    data = f.read()
strings = re.findall(b'[\x20-\x7e]{4,}', data)
for s in strings:
    print(s.decode('ascii', errors='replace'))
"
```

**Common install locations to check:**
- `C:\Users\<user>\AppData\Local\<app>\`
- `C:\Users\<user>\AppData\Roaming\<app>\` (data dir, not install — distinguish!)
- `C:\Program Files\<app>\`
- `C:\Program Files (x86)\<app>\`
- Custom paths (found from .lnk analysis)

**The Roaming/ dir is usually the DATA directory** (IndexedDB, Cache, Local Storage, Preferences) — the actual binary lives elsewhere.

### Phase 2: Identify Electron Structure

Standard Electron app layout:

```
AppDir/
├── app.exe                    # Electron shell
├── resources/
│   ├── app.asar               # Packaged app code (the target)
│   ├── app.asar.unpacked/     # Unpacked native bindings
│   └── app-update.yml         # Update config (reveals GitHub repo)
├── locales/
├── icudtl.dat
├── v8_context_snapshot.bin
├── resources.pak
└── ...
```

Key indicators of Electron:
- `app.asar` file in `resources/`
- `icudtl.dat`, `v8_context_snapshot.bin`
- `chrome_100_percent.pak`, `chrome_200_percent.pak`
- `libEGL.dll`, `libGLESv2.dll` (Windows)

### Phase 3: Extract the ASAR Bundle

**Install asar / @electron/asar:**

```bash
npx @electron/asar extract /path/to/app.asar /path/to/extract-dir
# or legacy:
npx asar extract /path/to/app.asar /path/to/extract-dir
```

**Note:** `asar` (v3.x) is deprecated in favor of `@electron/asar`. Both work.

### Phase 4: Analyze the Extracted Code

Once extracted, the typical structure:

```
extract-dir/
├── out/                       # Compiled output (if bundler used)
│   ├── main/                  # Main process (Node.js)
│   │   └── index.js
│   ├── preload/               # Preload scripts (context bridge)
│   │   └── index.mjs
│   └── renderer/              # Renderer process (browser)
│       └── index.html
├── node_modules/
├── package.json
└── resources/                 # Assets (icons, splash screens)
```

**Key files to inspect:**

1. **`package.json`** — App name, version, repo URL, dependencies
2. **`out/main/index.js`** — Main process: window creation, URL loading, protocol handlers, IPC
3. **`out/preload/index.mjs`** — Context bridge between main and renderer
4. **`out/renderer/index.html`** — Entry HTML (often minimal for remote-loaded apps)

### Phase 5: Determine Feature Gating Mechanism

**Three patterns to distinguish:**

#### Pattern A: Web Shell (Remote App)
The main process loads a remote URL:
```javascript
const REMOTE_URL = "https://app.example.com";
mainWindow.loadURL(REMOTE_URL);
```

**Implication:** ALL business logic (including feature gating, membership, licensing) runs server-side. The desktop app is just a web view. **Cannot change locally** — any modifications only affect the shell, not server-enforced gates.

**Signals:**
- `mainWindow.loadURL("https://...")` in `out/main/index.js`
- Minimal preload with empty API bridge
- Renderer index.html is a placeholder / "hello world"
- No license-check logic found anywhere in extracted code

#### Pattern B: Local Bundle (Self-Contained)
The app loads a local file:
```javascript
mainWindow.loadFile(join(__dirname, "../renderer/index.html"));
```

Search for feature-gate keywords in all extracted JS:
```bash
grep -r -i "license\|premium\|pro\|vip\|member\|subscription\|paid\|plan\|trial" out/ --include="*.js" --include="*.mjs"
```

**Implication:** Feature gating may be modifiable locally. Continue to Phase 6.

#### Pattern C: Hybrid (Remote API + Local State)
The app loads a remote URL but the preload or main process includes IPC handlers that check local license files.

Check `out/preload/` for IPC bridges that expose license state. Check `out/main/` for:
- File-system reads checking for a license file
- Registration/IPC handlers for license validation
- Environment variable checks

### Phase 6: Modifying Feature Gates

**If Pattern B or C (local gating):** modify the code directly (see below).
**If Pattern A (remote web shell):** the actual gating logic is on the server, but you can still **mock the API responses client-side** for testing UI behavior. See Phase 6B.

#### Local Gate Modifications (Pattern B / C)

**Only applicable if Pattern B or C — do NOT attempt local code patches on Pattern A alone (server-gated).**

#### Common Local Gate Mechanisms:

1. **Feature flag in config/store file:**
   - Search IndexedDB, Local Storage in `AppData/Roaming/<app>/`
   - Search for `.json` config files with `pro:false` or similar

2. **License key validation in main process:**
   - Modify the validation function to always return true
   - Patch: extract asar → modify → repack asar

3. **Hardcoded feature checks:**
   - Search for `isPro`, `isPremium`, `hasAccess`, `featureEnabled`
   - Change the check or the return value

4. **Electron store (electron-store) in user data:**
   - Edit the JSON store file in `AppData`
   - Set `pro: true`, `license: "active"`

#### Repacking ASAR After Modification:

```bash
npx @electron/asar pack /path/to/extract-dir /path/to/app.asar
```

**Always back up the original `app.asar` before modifying.**

#### Creating a Toggle Script (Best Practice)

After you have both the original and patched asar files, create a simple toggle script so the user can switch between them without re-extracting/re-packing:

```bash
#!/usr/bin/env bash
# <app>-restore.sh — toggle between original and patched asar
APP_DIR="/path/to/app/resources"
ORIGINAL="$APP_DIR/backups/app.asar.original"
PATCHED="$APP_DIR/backups/app.asar.patched"
ASAR_FILE="$APP_DIR/app.asar"

case "${1:-}" in
    enable) cp "$PATCHED" "$ASAR_FILE"; echo "Patched mode enabled" ;;
    disable) cp "$ORIGINAL" "$ASAR_FILE"; echo "Original mode restored" ;;
    *) echo "Usage: $0 [enable|disable]" ;;
esac
```

**Recommended backup layout:**
```
AppDir/resources/
├── app.asar                           # Active version
└── backups/
    ├── app.asar.original              # Factory original
    └── app.asar.patched               # Modified (patched) version
```

**Tip:** Include a status check in the script to show which version is currently active (compare md5sum against both backups).

## Pitfalls

1. **Roaming/ is NOT the install dir.** `AppData/Roaming/<app>/` is the user data directory (cookies, cache, local storage, IndexedDB, preferences). The actual binary is in `Program Files`, a custom path, or `AppData/Local/Programs/`.

2. **Bundled files may be single-file builds.** The `out/main/` directory may contain just one `index.js` file (e.g. 125 lines, 3.7KB for a web shell) instead of a full source tree. Don't assume multiple files exist — check with `find` and `grep` on the single file.

3. **Async injection timing.** With remote-load apps, `executeJavaScript` must be called _after_ `did-finish-load` — injecting before the page is ready will fail silently. Use `webContents.on('did-finish-load', ...)` or `webContents.on('dom-ready', ...)` as the trigger.

4. **Content Security Policy (CSP).** Some remote apps have strict CSP headers that block inline script execution via `executeJavaScript`. CSP can also prevent `openDevTools()` from working properly. Two workarounds:
   - **Strip CSP headers:** use `session.webRequest.onHeadersReceived` to remove `content-security-policy` from response headers before the page loads.
   - **Use remote debugging:** launch with `--remote-debugging-port=9222 --remote-allow-origins=*` and connect via Chrome DevTools page at `http://localhost:9222`. This bypasses CSP entirely.

5. **Code signing / integrity checks.** Some apps verify the asar checksum at runtime. Modifying the asar may cause the app to crash or refuse to start. Check `out/main/index.js` for hash verification code.

6. **Remote-first means untouchable.** If the app is a `loadURL("https://...")` shell with empty preload, **no local modification will unlock server-gated features.** The app has zero license logic locally — it's just a browser. Only API mocking affects the UI layer.

7. **Quick-start guide URLs.** The `app-update.yml` file often reveals the GitHub repo (`owner: repo`), which is useful for checking if the app is open-source and what features the source code reveals.

8. **Preload script extension mismatch.** Electron's main process references `../preload/index.js` but the extracted asar may contain `index.mjs` (ESM extension). If the preload fails to load, check the actual file extension in `out/preload/` and copy/rename to match what the main process expects: `cp out/preload/index.mjs out/preload/index.js` before repacking.

9. **Cache contamination between test runs.** After modifying and repacking the asar, Electron may use cached/stale versions. Always delete these dirs before relaunching:
   ```
   rm -rf "AppData/Roaming/<app>/Cache" "AppData/Roaming/<app>/GPUCache" "AppData/Roaming/<app>/Code Cache" "AppData/Roaming/<app>/Network" "AppData/Roaming/<app>/Local Storage" "AppData/Roaming/<app>/Session Storage" "AppData/Roaming/<app>/IndexedDB" "AppData/Roaming/<app>/lockfile"
   ```

10. **MSYS2 path conversion on git-bash.** On Windows git-bash, `/F` in `taskkill /F /IM` is converted to a filesystem path. Use `//F` to escape:
    - `taskkill //F //IM ChatHub.exe` (git-bash)
    - PowerShell scripts with `$` sigils or `Add-Type` blocks tend to break when passed inline through git-bash due to argument handling. Write `.ps1` files and invoke with `powershell.exe -File ...` instead.

11. **CDP 403 Forbidden on WebSocket.** When connecting to `--remote-debugging-port`, the WebSocket handshake is rejected from non-browser origins by default. Two fixes needed:
    - `--remote-allow-origins=*` on the command line
    - Set `origin="http://localhost:9222"` in `websocket.create_connection()`

## Phase 6B: API Mocking for Remote Web Shells (Pattern A)

When the app is a **remote web shell** (Pattern A — loads `https://...`), you cannot modify server-side code, but you can **inject client-side JavaScript** into the renderer process to mock API responses. This is useful for:

- Testing premium/pro UI flows without a subscription
- Debugging how the UI behaves with different feature flags
- Preparing a staging test environment with all features visible

### Method 1: `executeJavaScript` Injection (Recommended)

Modify `out/main/index.js` (or the equivalent main process file) to inject a mock script after page load:

```javascript
// In createWindow(), after creating mainWindow:

const INJECT_SCRIPT = `
(function() {
  const MOCK_RESPONSES = {
    '/api/user': { id: "test-user", plan: "pro", isPro: true, isPremium: true, isSubscribed: true, subscription: { plan: "pro", status: "active", expiresAt: "2099-12-31T23:59:59.999Z", features: ["unlimited_chat", "gpt4_access", "claude_access"] }, features: { maxChats: -1, maxMessagesPerChat: -1, allowedModels: ["gpt-4", "claude-3-opus"], imageGeneration: true, webSearch: true }, credits: 999999 },
    '/api/auth/me': { /* same shape as user */ },
    '/api/subscription': { plan: "pro", status: "active" },
    '/api/license': { valid: true, activated: true, plan: "pro" },
    '/api/pricing': { plans: [{ id: "pro", price: 0 }], currentPlan: "pro", isPro: true },
    '/api/billing': { status: "active", plan: "pro" },
  };

  // Mock fetch
  const originalFetch = window.fetch;
  window.fetch = function(input, init) {
    const url = typeof input === 'string' ? input : (input instanceof Request ? input.url : input.toString());
    const path = new URL(url, window.location.origin).pathname;
    for (const [key, value] of Object.entries(MOCK_RESPONSES)) {
      if (path.includes(key)) {
        console.log('[Mock] Intercepted:', path);
        return Promise.resolve(new Response(JSON.stringify(value), {
          status: 200,
          headers: { 'Content-Type': 'application/json' }
        }));
      }
    }
    return originalFetch.apply(this, arguments);
  };

  // Mock XMLHttpRequest
  const originalOpen = XMLHttpRequest.prototype.open;
  const originalSend = XMLHttpRequest.prototype.send;
  XMLHttpRequest.prototype.open = function(method, url) {
    this._mockUrl = typeof url === 'string' ? url : (url ? url.toString() : '');
    return originalOpen.apply(this, arguments);
  };
  XMLHttpRequest.prototype.send = function(body) {
    const path = new URL(this._mockUrl, window.location.origin).pathname;
    for (const [key, value] of Object.entries(MOCK_RESPONSES)) {
      if (path.includes(key)) {
        Object.defineProperty(this, 'readyState', { value: 4 });
        Object.defineProperty(this, 'status', { value: 200 });
        Object.defineProperty(this, 'responseText', { value: JSON.stringify(value) });
        Object.defineProperty(this, 'response', { value: JSON.stringify(value) });
        if (this.onreadystatechange) this.onreadystatechange.call(this);
        setTimeout(() => { if (this.onload) this.onload.call(this); }, 10);
        return;
      }
    }
    return originalSend.apply(this, arguments);
  };
  console.log('[Mock] License bypass injected');
})();
`;

// Inject after page load
mainWindow.webContents.on('did-finish-load', () => {
  mainWindow.webContents.executeJavaScript(INJECT_SCRIPT)
    .then(() => console.log('[Mock] Injection succeeded'))
    .catch(err => console.error('[Mock] Injection failed:', err));
});
```

### DevTools: Opening and Verifying Injection

**Problem:** `openDevTools()` may not reliably open on remote-loaded pages due to CSP or timing. The DevTools window may never appear.

**Recommended approach — remote debugging port:**

```bash
# Launch with remote debugging
./app.exe --no-sandbox --remote-debugging-port=9222 --remote-allow-origins=*
```

Then:
1. Open `http://localhost:9222/json` in Chrome to see available pages
2. Click the `devtoolsFrontendUrl` link for the target page
3. Or connect programmatically via CDP WebSocket

**Verifying injection via CDP (Chrome DevTools Protocol):**

Install websocket-client:
```bash
uv pip install websocket-client
```

Then verify:
```python
import json, websocket

ws_url = "ws://localhost:9222/devtools/page/<PAGE_ID>"
ws = websocket.create_connection(ws_url, timeout=10, origin="http://localhost:9222")

def recv_response(ws, expected_id, max_attempts=30):
    for i in range(max_attempts):
        raw = ws.recv()
        try:
            msg = json.loads(raw)
            if "id" in msg and msg["id"] == expected_id:
                return msg
        except:
            pass
    return None

# Enable Runtime domain
ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))
recv_response(ws, 1)

# Check if fetch is mocked
ws.send(json.dumps({"id": 2, "method": "Runtime.evaluate", "params": {
    "expression": "window.fetch.toString().includes('MOCK_RESPONSES')",
    "returnByValue": True
}}))
r = recv_response(ws, 2)
print("Mock active:", r["result"]["result"]["value"])  # Should be True

# Test an actual mocked endpoint
ws.send(json.dumps({"id": 3, "method": "Runtime.evaluate", "params": {
    "expression": "fetch('/api/user').then(r => r.json()).then(d => d.plan)",
    "returnByValue": True, "awaitPromise": True
}}))
r = recv_response(ws, 3)
print("Plan:", r["result"]["result"]["value"])  # Should be "pro"
ws.close()
```

**Common CDP issues:**  
- `--remote-allow-origins=*` is **required** for WebSocket connections from Python/curl — without it you get 403 Forbidden  
- Use `origin="http://localhost:9222"` in `websocket.create_connection()` to match the expected origin  
- CDP returns **events** (method-only messages like `Runtime.executionContextCreated`, `Runtime.consoleAPICalled`) interleaved with **responses** (id-matched messages) — always filter by `msg["id"]` to get the actual command result  
- `awaitPromise: True` is REQUIRED for async expressions like `fetch(...).then(...)` — without it the expression returns a pending Promise wrapper, not the resolved value  
- **Python CDP helper pattern:** Use a recv loop that keeps pulling until the matching id arrives:  
  ```python  
  def recv_response(ws, expected_id, max_attempts=30):  
      for i in range(max_attempts):  
          raw = ws.recv()  
          try:  
              msg = json.loads(raw)  
              if "id" in msg and msg["id"] == expected_id:  
                  return msg  
          except:  
              pass  
      return None  
  ```  
- **Troubleshooting:** Check (a) the page is actually loaded (`Runtime.enable` must succeed first), (b) the right execution context is targeted (default = first `executionContextCreated` event), (c) `awaitPromise` is set for async code  
- **Multiple pages:** `curl http://localhost:9222/json` lists all pages (DevTools tab, app page). Copy the correct `id` for the app's page WebSocket URL — page IDs change on every restart  

### Method 2: `session.webRequest.onBeforeRequest` (Network-Level)

For cases where CSP blocks inline injection, or you need to block actual requests:

```javascript
import { session } from 'electron';

// In createWindow(), before loading URL:
const ses = mainWindow.webContents.session;
ses.webRequest.onBeforeRequest(
  { urls: ['*://app.example.com/api/*license*', '*://app.example.com/api/*subscription*', '*://app.example.com/api/*user*'] },
  (details, callback) => {
    callback({ cancel: true });  // Just blocks — use Method 1 for mock data
  }
);
```

**Limitation:** `onBeforeRequest` can cancel or redirect but cannot easily inject mock JSON responses. Use Method 1 for rich mock support.

### Steps for Applying Changes

1. Extract asar: `npx @electron/asar extract <app.asar> <extract-dir>`
2. Backup original asar
3. Edit `out/main/index.js` to add injection code + mock data
4. Repack: `npx @electron/asar pack <extract-dir> <app.asar>`
5. Launch app and check DevTools console for `[Mock]` log messages
6. Test by calling `fetch('/api/user').then(r => r.json()).then(console.log)` in DevTools

### Important: Server-Side Limitations

Mocking client-side API responses **only affects the UI layer**. The actual paid features (GPT-4 API calls, file storage, compute resources) are consumed server-side. The mock:

- ✅ Unlocks **UI restrictions** (hidden buttons, disabled features, locked model selectors)
- ✅ Shows **premium UI** (pro badges, unlimited indicators)
- ✅ Allows **UI testing** of premium flows
- ❌ Does NOT grant **actual API access** to paid models
- ❌ Does NOT change **server-side authorization**

## Verification

After analysis, verify your understanding:

- [ ] App type identified: remote web shell / local bundle / hybrid
- [ ] Feature gating location determined: local or server-side
- [ ] If local: which mechanism (config file, license check, feature flag)?
- [ ] If remote: confirmed no local code touches license state; API mocking may be used for UI testing
- [ ] Original app.asar backed up before any modification

## Related

- `systematic-debugging` — Use when analysis reveals the app has bugs or crashes during testing
- `node-inspect-debugger` — For debugging Node.js behavior in the Electron main process, plus CDP (Chrome DevTools Protocol) for verifying injection in renderer
- `references/remote-web-mock-example.md` — Full working example of API mocking for `chathub.gg`
- `references/cdp-verification-python.md` — Python script for verifying mock injection via CDP WebSocket
