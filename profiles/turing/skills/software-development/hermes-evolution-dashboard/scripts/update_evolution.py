#!/usr/bin/env python3
"""
Hermes Evolution Updater
每天更新 hermes-evolution.html，注入最新的 Skills、记忆和进化数据。

Usage:
  python update_evolution.py

Expected outputs:
  ✅ 已更新: C:\Users\郑/hermes-evolution.html
     Skills: 88, 会话: 9, 消息: 951, 记忆: 0

Designed to be called from Hermes cron with:
  script: update_evolution.py
"""

import json, os, sqlite3, datetime, re

HERMES_HOME = os.path.expanduser("~/AppData/Local/hermes")
HTML_PATH = os.path.expanduser("~/hermes-evolution.html")

CATEGORY_ICONS = {
    "apple": "🍎", "autonomous-ai-agents": "🤖", "creative": "🎨",
    "data-science": "📊", "devops": "⚙️", "dogfood": "🐶",
    "email": "📧", "gaming": "🎮", "github": "🐙", "mcp": "🔌",
    "media": "🎵", "mlops": "🧪", "note-taking": "📝",
    "productivity": "🚀", "red-teaming": "⚠️", "research": "🔬",
    "smart-home": "🏠", "social-media": "📱", "software-development": "💻"
}


def collect_skills():
    skills, categories = [], {}
    skills_dir = os.path.join(HERMES_HOME, "skills")
    if not os.path.isdir(skills_dir):
        return skills, categories
    for cat in sorted(os.listdir(skills_dir)):
        cat_path = os.path.join(skills_dir, cat)
        if not os.path.isdir(cat_path):
            continue
        cat_skills = []
        for skill_name in sorted(os.listdir(cat_path)):
            spath = os.path.join(cat_path, skill_name)
            if not os.path.isdir(spath):
                continue
            skill_md = os.path.join(spath, "SKILL.md")
            desc = ""
            if os.path.exists(skill_md):
                with open(skill_md, encoding="utf-8", errors="replace") as f:
                    content = f.read(600)
                for line in content.split("\n")[:15]:
                    line = line.strip()
                    if line.startswith("description:"):
                        desc = line.split(":", 1)[1].strip().strip("\"'")
                        break
                if not desc:
                    for line in content.split("\n"):
                        if line.strip() and not line.startswith("#") and not line.startswith("---"):
                            desc = line.strip()[:120]
                            break
            cat_skills.append({"name": skill_name, "desc": desc, "category": cat})
            skills.append({"name": skill_name, "desc": desc, "category": cat})
        if cat_skills:
            categories[cat] = cat_skills
    return skills, categories


def collect_session_stats():
    db_path = os.path.join(HERMES_HOME, "state.db")
    sessions = messages = 0
    if os.path.exists(db_path):
        try:
            conn = sqlite3.connect(db_path)
            c = conn.cursor()
            c.execute("SELECT COUNT(*) FROM sessions")
            sessions = c.fetchone()[0]
            c.execute("SELECT COUNT(*) FROM messages")
            messages = c.fetchone()[0]
            conn.close()
        except Exception:
            pass
    return sessions, messages


def collect_memories():
    memories = []
    db_path = os.path.join(HERMES_HOME, "state.db")
    if os.path.exists(db_path):
        try:
            conn = sqlite3.connect(db_path)
            c = conn.cursor()
            c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='memory'")
            if c.fetchone():
                c.execute("SELECT target, content, created_at FROM memory ORDER BY id DESC LIMIT 20")
                for row in c.fetchall():
                    memories.append({
                        "type": "user" if row[0] == "user" else "system",
                        "typeLabel": "用户偏好" if row[0] == "user" else "系统知识",
                        "content": (row[1] or "")[:300]
                    })
            conn.close()
        except Exception:
            pass
    # Also check memory.db
    mem_db = os.path.join(HERMES_HOME, "memory.db")
    if os.path.exists(mem_db):
        try:
            conn = sqlite3.connect(mem_db)
            c = conn.cursor()
            c.execute("SELECT name FROM sqlite_master WHERE type='table'")
            for t in [r[0] for r in c.fetchall()]:
                try:
                    c.execute(f'SELECT * FROM "{t}" LIMIT 20')
                    cols = [d[0] for d in c.description]
                    for row in c.fetchall():
                        d = dict(zip(cols, row))
                        content = str(d.get("content", d.get("text", d.get("value", ""))))
                        if content and len(content) > 5:
                            memories.append({
                                "type": "core",
                                "typeLabel": "核心记忆",
                                "content": content[:300]
                            })
                except Exception:
                    pass
            conn.close()
        except Exception:
            pass
    return memories


def build_timeline():
    events = []
    db_path = os.path.join(HERMES_HOME, "state.db")
    if os.path.exists(db_path):
        try:
            conn = sqlite3.connect(db_path)
            c = conn.cursor()
            c.execute("SELECT id, title, created_at FROM sessions WHERE created_at IS NOT NULL ORDER BY created_at DESC LIMIT 30")
            for row in c.fetchall():
                created = row[2]
                if created:
                    date_str = created[:10] if isinstance(created, str) else str(created)[:10]
                    events.append({
                        "date": date_str,
                        "title": f"会话: {(row[1] or '未命名会话')[:40]}",
                        "desc": f"会话 ID: {row[0][:8]}..."
                    })
            conn.close()
        except Exception:
            pass
    usage_path = os.path.join(HERMES_HOME, "skills", ".usage.json")
    if os.path.exists(usage_path):
        with open(usage_path, encoding="utf-8") as f:
            usage = json.load(f)
        for name, info in usage.items():
            created = info.get("created_at", "")
            if created:
                events.append({
                    "date": created[:10],
                    "title": f"Skill 激活: {name}",
                    "desc": f"使用 {info.get('use_count', 0)} 次 · 查看 {info.get('view_count', 0)} 次 · 状态: {info.get('state', 'active')}"
                })
    events.sort(key=lambda e: e["date"], reverse=True)
    return events[:30]


def build_js_data():
    skills, categories = collect_skills()
    sessions, messages = collect_session_stats()
    memories = collect_memories()
    timeline = build_timeline()
    cap_list = []
    for cat, cat_skills in sorted(categories.items()):
        cap_list.append({
            "name": cat.replace("-", " ").title(),
            "count": len(cat_skills),
            "icon": CATEGORY_ICONS.get(cat, "📦")
        })
    return {
        "skills": skills,
        "stats": {"totalSkills": len(skills), "categories": len(categories), "sessions": sessions, "messages": messages},
        "capabilities": cap_list,
        "memories": memories,
        "timeline": timeline
    }


def update_html():
    data = build_js_data()
    with open(HTML_PATH, "r", encoding="utf-8") as f:
        html = f.read()
    js_data = json.dumps(data, indent=2, ensure_ascii=False)
    pattern = r'const DATA = \{.*?\};'
    replacement = f'const DATA = {js_data};'
    new_html = re.sub(pattern, replacement, html, flags=re.DOTALL)
    if new_html == html:
        print("❌ 失败: 未找到 const DATA = {...}; 占位符")
        return
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(new_html)
    print(f"✅ 已更新: {HTML_PATH}")
    print(f"   Skills: {data['stats']['totalSkills']}, 会话: {data['stats']['sessions']}, 消息: {data['stats']['messages']}, 记忆: {len(data['memories'])}")


if __name__ == "__main__":
    update_html()
