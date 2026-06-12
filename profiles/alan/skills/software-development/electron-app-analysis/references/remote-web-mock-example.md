# Remote Web Shell API Mocking — ChatHub Desktop Example

This reference documents a real session where API mocking was applied to ChatHub Desktop v0.5.0 (an Electron web shell loading `https://app.chathub.gg`).

## App Profile

| Field | Value |
|---|---|
| App | ChatHub Desktop |
| Version | 0.5.0 |
| Install path | `D:\Chathub\` |
| Asar path | `D:\Chathub\resources\app.asar` |
| Main process | `out/main/index.js` |
| Preload | `out/preload/index.mjs` (ref'd as `.js` — copy needed) |
| Type | **Remote Web Shell** (Pattern A) |
| GitHub | `github:chathub-dev/chathub-desktop` |

## Discovery Steps

1. Found shortcut at `C:\Users\郑\Desktop\软件\ChatHub.lnk`
2. Read .lnk binary to extract target path: `D:\Chathub\ChatHub.exe`
3. Extracted asar: `npx asar extract app.asar app`
4. Read `out/main/index.js` — confirmed `loadURL("https://app.chathub.gg")` with empty preload
5. No license/premium code found in extracted bundle (server-gated)

## Preload Fix

The main process references `../preload/index.js` but the extracted bundle only has `index.mjs`. Fix:
```bash
cp out/preload/index.mjs out/preload/index.js
```
Then repack the asar.

## Verified Mock (from production log)

```
[ChatHub-Mock] License bypass injected
[ChatHub-Mock] Intercepted: /api/user/usage
[ChatHub-Mock] Intercepted: /api/user
[ChatHub-Mock] Intercepted: /api/user/prompts
```

These three endpoints were confirmed at runtime. The mock script intercepted `fetch` calls matching those path prefixes and returned pro-tier JSON responses.

## Verified Mock Data Shapes

The app's remote API expects these shapes (confirmed via CDP Runtime evaluation):

### User Profile (`/api/user`, `/api/auth/me`)
```json
{
  "id": "test-user-001",
  "email": "test@chathub.gg",
  "plan": "pro",
  "tier": "premium",
  "isPro": true,
  "isPremium": true,
  "isSubscribed": true,
  "subscription": {
    "plan": "pro",
    "status": "active",
    "expiresAt": "2099-12-31T23:59:59.999Z",
    "features": [
      "unlimited_chat", "gpt4_access", "claude_access",
      "gemini_access", "file_upload", "image_generation",
      "web_search", "custom_instructions", "long_context"
    ]
  },
  "features": {
    "maxChats": -1,
    "maxMessagesPerChat": -1,
    "maxFileSize": 1073741824,
    "allowedModels": ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo",
                      "claude-3-opus", "claude-3-sonnet", "claude-3-haiku",
                      "gemini-pro", "gemini-ultra"],
    "imageGeneration": true,
    "webSearch": true,
    "fileUpload": true,
    "customInstructions": true,
    "apiAccess": true
  },
  "credits": 999999
}
```

### License (`/api/license`)
```json
{
  "valid": true,
  "activated": true,
  "plan": "pro",
  "tier": "premium",
  "expiresAt": "2099-12-31T23:59:59.999Z"
}
```

### Subscription (`/api/subscription`)
```json
{
  "plan": "pro",
  "status": "active",
  "tier": "premium",
  "expiresAt": "2099-12-31T23:59:59.999Z"
}
```

### Additional Endpoints Covered in Mock
- `/api/user/usage` → returns pro-tier usage limits
- `/api/user/prompts` → returns prompt-related config
- `/api/billing` → `{ status: "active", plan: "pro", nextBilling: null }`
- `/api/checkout` → `{ url: null, success: true, message: "Already subscribed" }`
- `/api/pricing` / `/api/plans` → returns currentPlan: "pro", price: 0

## Key Learnings

### `npx asar` Command on Windows
- `npx asar extract <target> <dest>` works from any directory
- `npx asar pack <src-dir> <target.asar>` to repack
- Asar v3.x works fine despite deprecation notice saying "use @electron/asar"

### MSYS2 Path Conversion on Windows
- On git-bash, `/F` gets converted to a filesystem path. Use `//F` to pass `/F` flag to Windows commands:
  - `taskkill //F //IM ChatHub.exe` (git-bash) vs `taskkill /F /IM ChatHub.exe` (cmd.exe)

### Electron App Redirection
- `mainWindow.webContents.openDevTools({ mode: "detach" })` opens DevTools in a separate window
- `webSecurity: false` in webPreferences allows cross-origin requests (useful for testing)
- `executeJavaScript` returns a Promise — catch injection failures
- Injection must happen AFTER `did-finish-load`, not before

### Cache Issues on Restart
- Delete `AppData/Roaming/<app>/Cache/`, `GPUCache/`, `Code Cache/`, `Network/`, `Local Storage/`, `Session Storage/`, `IndexedDB/` between test runs to force clean state
- Lock file: delete `lockfile` if app won't start after crash

## Full Example: Modified `out/main/index.js`

See the SKILL.md Phase 6B for the template. The actual injected script from this session:

- Overrides `window.fetch` with path-matching mock responses
- Overrides `XMLHttpRequest.prototype.send` as fallback
- Covers these endpoint patterns: `/api/user`, `/api/auth/me`, `/api/profile`, `/api/license`, `/api/subscription`, `/api/pricing`, `/api/billing`, `/api/checkout`, `/api/plans`, `/api/user/usage`, `/api/user/prompts`
