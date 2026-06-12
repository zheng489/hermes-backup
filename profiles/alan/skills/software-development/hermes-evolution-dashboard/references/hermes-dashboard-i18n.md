# Hermes Dashboard i18n — Changing Default Language

The Hermes Web Dashboard (``hermes dashboard --tui``) has a built-in i18n system with 17+ languages. By default it uses English.

## How to Change

The default locale is set in `web/src/i18n/context.tsx`:

```typescript
function getInitialLocale(): Locale {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored && isLocale(stored)) return stored;
  } catch {
    // SSR or privacy mode
  }
  return "en";  // ← Change this to "zh" for Simplified Chinese
}
```

Change `return "en"` to `return "zh"` and rebuild the web app.

## Available Locales

| Code | Language |
|------|----------|
| `en` | English (default) |
| `zh` | Simplified Chinese (简体中文) |
| `zh-hant` | Traditional Chinese (繁體中文) |
| `ja` | Japanese (日本語) |
| `ko` | Korean (한국어) |
| `de` | German |
| `es` | Spanish |
| `fr` | French |
| `ru` | Russian |
| `tr` | Turkish |
| `uk` | Ukrainian |
| `af` | Afrikaans |
| `it` | Italian |
| `ga` | Irish |
| `pt` | Portuguese |
| `hu` | Hungarian |

## Rebuild Process

```bash
# 1. Edit the locale
# Edit web/src/i18n/context.tsx, change `return "en"` to `return "zh"`

# 2. Rebuild
cd <hermes-source>/web
npm run build

# 3. Restart dashboard
hermes dashboard --stop
hermes dashboard --port 9119 --tui
```

The build output goes to `../hermes_cli/web_dist/` which is what the dashboard server serves.

## Important

Changes require a full rebuild (`npm run build`) and dashboard restart. A browser hard refresh (Ctrl+F5) is NOT enough — the locale is baked into the JS bundle at build time.
