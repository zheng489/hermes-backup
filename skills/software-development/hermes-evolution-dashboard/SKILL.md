---
name: hermes-evolution-dashboard
description: "Create and maintain an HTML evolution dashboard showing Hermes Agent's growth in skills, memory, sessions, and capabilities — with daily cron updates."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, dashboard, evolution, html, cron, visualization]
    related_skills: [hermes-agent, cronjob]
---

# Hermes Evolution Dashboard

## Overview

Generate a self-contained HTML page that visualizes Hermes Agent's evolution over time: installed skills (count, categories, descriptions), persistent memories, session statistics, and a chronological timeline. The HTML is updated daily via a cron job so the user can open it in a browser and see Hermes's growth trajectory.

The dashboard uses a dark cosmic theme (深色主题) with cyan-purple gradients, card-based layouts, and smooth hover animations — designed for the user to casually inspect and feel the progress.

## File Layout

```
~/hermes-evolution.html                          ← Generated HTML dashboard
~/AppData/Local/hermes/scripts/update_evolution.py ← Daily updater script
```

The cron job is named "进化档案每日更新", runs at 09:00 daily, and invokes the script via Hermes cron's `script` field (not prompt-driven).

## Core Data Sources

| Source | What it provides |
|--------|-----------------|
| `~/.hermes/skills/` | Installed skills by category |
| `~/.hermes/skills/.usage.json` | Skill usage stats (use_count, view_count, patch_count) |
| `~/.hermes/state.db` | Session count, message count, session timeline |
| `~/.hermes/memory.db` | Memory entries (if external memory provider configured) |

## When to Use

- User asks for an "evolution page", "growth tracker", "进化记录", "进化档案"
- User wants to see what skills Hermes has accumulated
- User wants to see memory growth, session stats, or a timeline of changes
- Setting up a daily cron update for any static HTML report

## Data Sources

All data is read from the local Hermes install:

| Data | Source | Notes |
|------|--------|-------|
| Skills list | `~/.hermes/skills/<category>/<name>/SKILL.md` | Walk all subdirs, read frontmatter for description |
| Skill usage stats | `~/.hermes/skills/.usage.json` | use_count, view_count, patch_count, created_at |
| Sessions & messages | `~/.hermes/state.db` (SQLite) | `SELECT COUNT(*) FROM sessions/messages` |
| Memories | `~/.hermes/state.db` table `memory` | target='user' or 'memory', content field |
| Timeline | Derived from usage.json dates + session created_at | Sorted descending, newest first |

## Dashboard Structure

The HTML follows a fixed template with a JavaScript `DATA` object at the top that gets replaced by the updater script:

```
const DATA = {
  skills: [{name, desc, category}, ...],
  stats: {totalSkills, categories, sessions, messages},
  capabilities: [{name, count, icon}, ...],
  memories: [{type, typeLabel, content}, ...],
  timeline: [{date, title, desc}, ...]
};
```

### Sections (from top to bottom)

1. **Header** — avatar circle with glow animation, title "Hermes 进化记录", subtitle, update timestamp
2. **Stats Grid** — 4 auto-fit cards showing: total skills, capability areas, sessions, messages
3. **Evolution Overview** — 3-column gradient card: skills count, memory count, avg messages per session
4. **Capabilities** — badge-style tags grouped by category with item counts
5. **Skills Grid** — auto-fill cards (min 280px), each with name, category badge, description, hover lift + top gradient line
6. **Memories** — type-colored cards (pink=user, green=system, blue=core)
7. **Timeline** — left vertical gradient line with circle markers, date + content card per event
8. **Footer** — attribution with host platform note

### Design Spec (Dark Theme)

```css
background: linear-gradient(135deg, #0a0a0f, #1a1a2e, #16213e)
accent: #667eea → #764ba2 (cyan-purple gradient)
text: #e0e0e0 primary / #888 secondary / #666 muted
card bg: rgba(255,255,255,0.03), border: rgba(255,255,255,0.08), radius: 16px
font: 'Noto Sans SC', fallback system sans
hover: translateY(-4px) + border glow
max-width: 1000px, responsive to 2-col/1-col
```

## Implementation Steps

### 1. Create the HTML template

Write to `~/hermes-evolution.html` (at user home). The template contains:
- Full HTML/CSS structure
- Empty `const DATA = { skills: [], stats: {...}, ... };` section for the updater to fill

### 2. Create the Python updater script

Write to `~/AppData/Local/hermes/scripts/update_evolution.py` (Hermes scripts dir for cron compatibility) — a standalone Python script (no Hermes dependencies) that:
- Collects all data from the sources above
- Reads the HTML template
- Replaces the `const DATA = {...};` section via regex
- Writes the updated HTML back

### 3. Set up daily cron

```bash
# Copy script to Hermes scripts dir first:
cp ~/scripts/update_evolution.py ~/AppData/Local/hermes/scripts/update_evolution.py

# Then create the cron job (script path must be relative to ~/.hermes/scripts/):
cronjob action=create \\
  schedule="0 9 * * *" \\
  name="进化档案每日更新" \\
  script="update_evolution.py"
```

The script MUST live under `~/.hermes/scripts/` (or `~/AppData/Local/hermes/scripts/` on Windows). Absolute paths are rejected by the cron API.

## Key Patterns

### Replacing DATA in HTML (regex)

```python
import re
pattern = r'const DATA = \{.*?\};'
replacement = f'const DATA = {json.dumps(data, ensure_ascii=False)};'
new_html = re.sub(pattern, replacement, html, flags=re.DOTALL)
```

### Reading skill descriptions from SKILL.md

```python
with open(skill_md, encoding="utf-8", errors="replace") as f:
    content = f.read(600)
for line in content.split("\n")[:15]:
    if line.strip().startswith("description:"):
        desc = line.split(":", 1)[1].strip().strip("\"'")
        break
```

### Category icons mapping

```python
CATEGORY_ICONS = {
    "apple": "🍎", "autonomous-ai-agents": "🤖", "creative": "🎨",
    "data-science": "📊", "devops": "⚙️", "github": "🐙",
    "media": "🎵", "mlops": "🧪", "productivity": "🚀",
    "research": "🔬", "software-development": "💻", ...
}
```

## Common Pitfalls

1. **Path encoding on Windows.** Use `os.path.expanduser("~/AppData/Local/hermes")` — never hardcode the full path string with Chinese characters, as it breaks in sandbox/Python subprocesses.

2. **SQLite access in cron.** The `state.db` may be locked if Hermes is running. Handle with try/except and report "locked" status gracefully in the dashboard.

3. **regex DOTALL flag.** The `const DATA` block spans multiple lines. Always use `re.DOTALL` when matching it, or the replacement will silently fail and the HTML won't update.

4. **CSS class naming.** The skills grid uses class `skill-card` (not `skill`), timeline uses `timeline-item` — match the template exactly when injecting HTML.

## User Preferences (Chinese Windows 10 User)

The user speaks Chinese and works on Windows 10 with git-bash. Key interaction rules:

- **Do exactly as instructed, step by step.** When the user gives numbered instructions, execute them one at a time and report each step's output. Do NOT jump ahead, try alternatives, or retry with different parameters without permission.
- **Stop on "停" (stop).** When told to stop any activity, stop immediately — do not finish the current operation, do not propose alternatives, do not clean up.
- **Start fresh on "忘掉...开始新的征程" (forget...start a new journey).** This means abandon all previous context about the failed approach and begin something entirely new.
- **All file paths go under `C:\Users\郑\`.** Use `os.path.expanduser("~/...")` or literal `C:\Users\郑\...` paths.
- **Preferred approach for desktop tools:** Python scripts using `customtkinter` for a dark-themed native Windows GUI, rather than browser-based UIs or WSL-dependent solutions.
- **Evolution tracking HTML** lives at `C:\Users\郑\hermes-evolution.html` and is updated daily at 09:00 via cron.

## Support Files

| File | Purpose |
|------|---------|
| `scripts/update_evolution.py` | Standalone Python updater — collects data from state.db + skill dirs, patches the HTML's DATA section via regex |
| `references/hermes-dashboard-i18n.md` | How to change the Dashboard's default language and rebuild |

## Verification Checklist

- [ ] Open `~/hermes-evolution.html` in a browser — all 6 sections render
- [ ] Stat numbers are non-zero (skills, sessions, messages)
- [ ] Skills show with category badges and descriptions
- [ ] Timeline events have dates and are sorted newest-first
- [ ] Run `update_evolution.py` again — the date stamp changes
- [ ] Hover effects work: cards lift, borders glow
- [ ] Resize to mobile width — layout collapses to 1-2 columns
