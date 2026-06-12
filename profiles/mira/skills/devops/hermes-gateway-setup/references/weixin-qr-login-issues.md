# WeChat (Weixin) QR Login Troubleshooting

## Symptom: QR code displayed, user scanned on phone, but nothing happens

This happens when the user **scans** the QR code but does NOT tap **"确认登录" (Confirm Login)** on their phone. Scanning alone fetches the login challenge — tapping confirm sends the approval.

### Fix
1. Press Ctrl+C to abort the stuck wizard
2. Re-run `hermes gateway setup`
3. Select Weixin
4. Wait for QR code
5. User scans with phone WeChat
6. **User MUST tap "确认登录" on phone**

## Symptom: `hermes gateway setup` shows garbled output / PTY issues on Windows git-bash

The interactive setup wizard uses prompt_toolkit/curses-like rendering that doesn't work well from git-bash's mintty terminal when run via Hermes Agent's subprocess transport.

### Options
1. Run `hermes gateway setup` from a **native cmd.exe** or **PowerShell** window directly (not from inside an agent session)
2. Skip the wizard entirely and configure manually:
   - Obtain QR URL programmatically:
     ```python
     from gateway.platforms.weixin import qr_login
     result = await qr_login(hermes_home)
     # result contains QR URL in the output
     ```
   - Copy the URL to phone browser, open, and scan with WeChat
   - Save credentials to `~/.hermes/weixin/accounts/`

## Symptom: WeChat account requires re-login

If the gateway logs show `errcode=-14`, the session has expired. Re-run:
```bash
hermes gateway setup
```
to get a fresh QR code.
