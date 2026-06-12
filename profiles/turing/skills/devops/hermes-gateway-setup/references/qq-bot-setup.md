# QQ Bot Gateway Configuration Reference

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `QQ_APP_ID` | Yes | — | QQ Bot App ID from q.qq.com |
| `QQ_CLIENT_SECRET` | Yes | — | QQ Bot App Secret from q.qq.com |
| `QQ_ALLOW_ALL_USERS` | No | false | Set `true` to skip QQ platform allowlist during testing |
| `GATEWAY_ALLOW_ALL_USERS` | No | false | **Also needed** for unfettered access — bypasses the gateway auth-approval flow. Without this, users clicking "允许" on auth buttons get `Rejected unauthorized approval click` |
| `QQ_ALLOWED_USERS` | No | open | Comma-separated user OpenIDs for allowlist mode |
| `QQ_SANDBOX` | No | false | Route to QQ sandbox gateway for dev testing |
| `QQBOT_HOME_CHANNEL` | No | — | OpenID for cron/notification delivery |
| `QQ_STT_API_KEY` | No | — | API key for custom STT provider (fallback) |
| `QQ_STT_BASE_URL` | No | glm-asr URL | STT provider base URL |
| `QQ_STT_MODEL` | No | glm-asr | STT model name |

## config.yaml Platform Config

```yaml
platforms:
  qq:
    enabled: true
    extra:
      app_id: "<your-app-id>"            # Optional if set in .env
      client_secret: "<your-secret>"     # Optional if set in .env
      markdown_support: true             # Enable QQ markdown (msg_type 2). Config-only.
      dm_policy: "open"                  # open | allowlist | disabled
      allow_from: ["user_openid_1"]
      group_policy: "open"               # open | allowlist | disabled
      group_allow_from: ["group_openid_1"]
      stt:
        provider: "zai"                  # zai (GLM-ASR), openai (Whisper)
        baseUrl: "https://open.bigmodel.cn/api/coding/paas/v4"
        apiKey: "<your-stt-key>"
        model: "glm-asr"
```

## Manual Configuration (Skip Interactive Wizard)

For environments where `hermes gateway setup` doesn't work well (git-bash PTY, SSH, etc.):

```bash
# Write .env directly
echo 'QQ_APP_ID=<your-app-id>' >> "$HERMES_HOME/.env"
echo 'QQ_CLIENT_SECRET=<your-secret>' >> "$HERMES_HOME/.env"
echo 'QQ_ALLOW_ALL_USERS=true' >> "$HERMES_HOME/.env"

# Register platform in config.yaml (top-level platforms, NOT display.platforms)
hermes config set platforms.qq.enabled true
hermes config set platforms.qq.extra.dm_policy "open"
hermes config set platforms.qq.extra.group_policy "open"

# Start gateway
hermes gateway
```

**Note:** The secret from q.qq.com may include punctuation — paste it exactly as shown. After writing .env, verify with `grep "^QQ_" "$HERMES_HOME/.env"`. The value will show as `***` in output but is actually correct.

## Verification Commands

```bash
# Check env vars are set (output may show *** but file is correct)
grep "^QQ_" "$HERMES_HOME/.env"

# Alternative: verify raw bytes (bypass secret masking)
# NOTE: Use 'python' not 'python3' on systems where python3 is missing (e.g. git-bash on Windows)
python -c "
import os
with open(os.environ['HERMES_HOME'] + '/.env', 'rb') as f:
    for line in f.read().split(b'\n'):
        if b'QQ_CLIENT_SECRET' in line:
            v = line.split(b'=', 1)[1]
            print(f'secret ok, len={len(v)}, prefix={v[:4]}')
"

# Check config.yaml has top-level platforms.qq
grep -A5 "^platforms:" "$HERMES_HOME/config.yaml" | grep -A5 "qq:"

# View gateway logs
tail -50 "$HERMES_HOME/logs/gateway.log"
```

## Successful Connection Log

When the QQ Bot gateway connects successfully, expect:

```
Connecting to qqbot...
[QQBot:<app-id>] Access token refreshed, expires in 6902s
[QQBot:<app-id>] Gateway URL: wss://api.sgroup.qq.com/websocket
[QQBot:<app-id>] WebSocket connected to wss://api.sgroup.qq.com/websocket
[QQBot:<app-id>] Connected
[QQBot:<app-id>] Identify sent
✓ qqbot connected
Gateway running with 1 platform(s)
[QQBot:<app-id>] Ready, session_id=<uuid>
```

## .env Secret Masking Trap

When you `grep` or `cat` secret values from `.env` inside a Hermes session, the output layer masks them as `***` even when the actual file content is correct. To verify the real file content, read raw bytes:

```python
with open(path, 'rb') as f:
    for line in f.read().split(b'\n'):
        if b'QQ_CLIENT_SECRET' in line:
            val = line.split(b'=', 1)[1]
            print(f'secret length: {len(val)}, starts with: {val[:4]}')
```

## Common Error Patterns

| Error | Cause | Fix |
|-------|-------|-----|
| Bot connects then disconnects immediately | Invalid App ID / Secret or missing Intents | Verify credentials at q.qq.com, enable required Intents |
| "No messaging platforms enabled" | Platform registered under `display.platforms` not `platforms` | `hermes config set platforms.qq.enabled true` |
| Voice messages not transcribed | Missing STT API key or QQ has no ASR text | Set `QQ_STT_API_KEY` or check for `asr_refer_text` in message data |
| Messages not delivered | User not in allowlist, or bot not @-mentioned in group | Set `QQ_ALLOW_ALL_USERS=true` for testing, or @ the bot |
| `Rejected unauthorized approval click` in logs | User clicks auth button but `GATEWAY_ALLOW_ALL_USERS` is not set | `echo 'GATEWAY_ALLOW_ALL_USERS=true' >> "$HERMES_HOME/.env"` then restart gateway |
| Gateway no longer responds / logs are hours old | Gateway process exited | `hermes gateway` (or add auto-start at boot) |

## First-Responder Diagnosis: "QQ机器人用不了"

When a user reports their QQ bot isn't working, follow this order (most likely first):

### Step 1 — Check if gateway is running
```bash
ps aux | grep -i "hermes.*gateway" | grep -v grep
```
No output = gateway is dead. Most common cause.

### Step 2 — Check gateway logs for recent activity
```bash
tail -50 "$HERMES_HOME/logs/gateway.log"
```
- If the last entry is old (hours ago) → gateway stopped (Step 1)
- If last entry shows errors → diagnose the error
- If last entry shows `Ready, session_id=...` → gateway *was* connected successfully

### Step 3 — If gateway is running but not responding
```bash
grep -i "disconnect\|error\|failed\|rejected" "$HERMES_HOME/logs/gateway.log" | tail -20
```
Common patterns:
- `WebSocket disconnected` — network issue
- `Access token refreshed` then nothing → check QQ_APP_ID and QQ_CLIENT_SECRET
- `Rejected unauthorized approval click` → set `GATEWAY_ALLOW_ALL_USERS=true`

### Step 4 — Verify .env and config
```bash
grep "^QQ_" "$HERMES_HOME/.env"
grep -A5 "^platforms:" "$HERMES_HOME/config.yaml" | grep -A5 "qq:"
```

### Step 5 — Restart
```bash
hermes gateway
```
Keep the terminal open. Test by sending a message from QQ.

### Gateway Log Patterns Reference

| Log Line | Meaning |
|----------|---------|
| `Access token refreshed, expires in 6902s` | Auth OK, token good for ~2h |
| `WebSocket connected to wss://api.sgroup.qq.com/websocket` | Network OK |
| `✓ qqbot connected` | Platform adapter registered |
| `Ready, session_id=...` | Fully initialized, listening for messages |
| `C2C message: ... content='你好'` | Incoming DM received |
| `response ready: ... time=4.9s` | Agent processed and returned a response |
| `Sending response (41 chars) to ...` | Response sent back to QQ |
| `Rejected unauthorized approval click` | User interaction blocked by auth policy |
