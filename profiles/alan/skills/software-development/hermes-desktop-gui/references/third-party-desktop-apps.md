# Third-Party Hermes Desktop Apps

> Discovered June 2026 when a user asked to "download hermes desktop" — they
> were looking for a pre-built desktop app, not instructions to build one.

---

## CC Switch (Recommended)

- **Repo:** https://github.com/farion1231/cc-switch
- **Stars:** ~91K (as of June 2026)
- **Tech:** Rust + Tauri 2 (cross-platform, lightweight)
- **License:** MIT
- **Website:** https://ccswitch.io

### Scope

All-in-one manager for Claude Code, Claude Desktop, Codex, Gemini CLI,
OpenCode, OpenClaw, and Hermes Agent. Not Hermes-specific — it's a launcher
that wraps multiple AI CLI tools in a unified desktop UI.

### Windows Downloads (latest: v3.16.1)

From https://github.com/farion1231/cc-switch/releases/latest:

- **`CC-Switch-v3.16.1-Windows.msi`** (13 MB) — installer, writes to
  Program Files + Start Menu. Recommended for most users.
- **`CC-Switch-v3.16.1-Windows-Portable.zip`** (12 MB) — zip archive,
  extract and run. Good for portable/USB use.

### SmartScreen Warning (Windows)

The installer is not code-signed. Windows SmartScreen will warn on first
launch — click "More info" → "Run anyway".

### Language Support

README available in English, 中文, 日本語, Deutsch. Chinese-speaking
users are well-supported.

---

## hermes-desktop (Alternative)

- **Repo:** https://github.com/fathah/hermes-desktop
- **Stars:** ~10K (as of June 2026)
- **Tech:** TypeScript + Electron (heavier than Tauri)
- **License:** MIT
- **Download:** https://hermesagents.cc/

### Scope

Hermes Agent only — a dedicated desktop companion for installing,
configuring, and chatting with Hermes Agent. More focused than CC Switch.

### Active Development

README says "in active development — features may change, some things
might break." Has Telegram group, GitHub Issues for bug reports.

### SmartScreen Warning (Windows Same)

Same code-signing situation as CC Switch.

---

## Comparison

| Feature | CC Switch | hermes-desktop |
|---------|-----------|----------------|
| Supports Hermes | ✅ | ✅ (dedicated) |
| Supports Claude Code | ✅ | ❌ |
| Supports Codex | ✅ | ❌ |
| Supports Gemini CLI | ✅ | ❌ |
| Framework | Tauri 2 (Rust) | Electron (TypeScript) |
| RAM usage | Lower | Higher |
| Stars | ~91K | ~10K |
| Chinese docs | ✅ | ✅ |
| First release | Aug 2025 | Apr 2026 |
