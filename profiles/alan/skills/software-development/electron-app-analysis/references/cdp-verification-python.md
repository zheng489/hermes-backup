# CDP Verification of API Mock Injection

When you've modified an Electron app's `out/main/index.js` to inject mock API responses via `executeJavaScript`, use this Python-based CDP flow to verify the injection actually worked. This is more reliable than relying on `openDevTools()` which may be blocked by CSP or fail silently.

## Prerequisites

```bash
uv pip install websocket-client
```

## Full Script

```python
import json
import websocket

# Step 1: Get the page ID from the debug endpoint
# Run this first to find your target page:
#   curl http://localhost:9222/json
# Then copy the 'id' of the target page (not DevTools page)

PAGE_ID = "PASTE_PAGE_ID_HERE"
WS_URL = f"ws://localhost:9222/devtools/page/{PAGE_ID}"

ws = websocket.create_connection(WS_URL, timeout=10, origin="http://localhost:9222")

def recv_response(ws, expected_id, max_attempts=30):
    """Keep receiving until we get a message with matching id.
    CDP interleaves events (no 'id' field) with responses (has 'id' field).
    """
    for i in range(max_attempts):
        raw = ws.recv()
        try:
            msg = json.loads(raw)
            if "id" in msg and msg["id"] == expected_id:
                return msg
        except:
            pass
    return None

# 1. Enable Runtime domain (required before evaluate)
ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))
recv_response(ws, 1)

# 2. Check if fetch was mocked
ws.send(json.dumps({
    "id": 2,
    "method": "Runtime.evaluate",
    "params": {
        "expression": "window.fetch.toString().includes('MOCK_RESPONSES')",
        "returnByValue": True,
        "awaitPromise": False
    }
}))
r = recv_response(ws, 2)
mock_active = r["result"]["result"]["value"]
print(f"Mock active: {mock_active}")

# 3. Test an actual mocked endpoint (async)
if mock_active:
    ws.send(json.dumps({
        "id": 3,
        "method": "Runtime.evaluate",
        "params": {
            "expression": (
                "fetch('/api/user')"
                ".then(r => r.json())"
                ".then(d => ({plan: d.plan, isPro: d.isPro, isPremium: d.isPremium}))"
                ".catch(e => 'Error: ' + e.message)"
            ),
            "returnByValue": True,
            "awaitPromise": True
        }
    }))
    r = recv_response(ws, 3)
    result = r.get("result", {}).get("result", {})
    print(f"User API result: {json.dumps(result, indent=2, ensure_ascii=False)}")

ws.close()
```

## Common Issues

| Error | Fix |
|---|---|
| `Handshake status 403 Forbidden` | Add `--remote-allow-origins=*` to app launch args |
| `Timed out waiting for response` | Increase `max_attempts` or `timeout`; try `ws.recv()` in a loop first |
| `Cannot find context with specified id` | The page may have navigated since you got the page ID; re-fetch from `/json` |
| `awaitPromise: True` returning empty | The evaluate expression must return a **Promise** (e.g. `fetch(...).then(...)`) |
| `ws.recv()` returns events only | CDP sends events (Runtime.consoleAPICalled, etc.) between responses — always filter by `msg["id"]` |

## Quick Check Without Python

Open a **real Chrome browser** and navigate to:
```
http://localhost:9222/json
```

Click any `devtoolsFrontendUrl` link — it opens a full DevTools for the target page directly in Chrome, with CSP bypassed.
