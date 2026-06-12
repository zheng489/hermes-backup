# Weekly Trending Discovery

当用户要求「找本周热门项目」、「看看最近有什么好东西」时使用。与 discovery 工作流不同，这里的目标不是安装技能，而是发现有用项目。

## 方法一：GitHub Trending 页面抓取（推荐）

用 curl 抓取 GitHub Trending 的语言专属页（稳定，无需认证）：

```python
import subprocess, re, html as html_mod

CURL = r"C:\Program Files\Git\mingw64\bin\curl.exe"

def fetch_trending(language=""):
    url = f"https://github.com/trending/{language}?since=weekly"
    result = subprocess.run(
        [CURL, "-s", "--max-time", "10", url],
        capture_output=True, text=True, timeout=15
    )
    html_content = result.stdout
    articles = html_content.split('<article class="Box-row">')[1:]
    repos = []
    for art in articles:
        m = re.search(r'href="/([^"/]+/[^"/]+)"', art)
        full_name = m.group(1) if m else continue
        
        m = re.search(r'<p[^>]*class="[^"]*col-9[^"]*"[^>]*>\s*(.*?)\s*</p>', art, re.DOTALL)
        desc = html_mod.unescape(re.sub(r'<[^>]+>', '', m.group(1)).strip()) if m else ""
        
        m = re.search(r'([\d,]+)\s*stars?\s', art)
        stars = int(m.group(1).replace(",", "")) if m else 0
        
        m = re.search(r'itemprop="programmingLanguage"[^>]*>([^<]+)<', art)
        lang = m.group(1).strip() if m else ""
        
        repos.append({"full_name": full_name, "description": desc, "stars": stars, "language": lang})
    return repos
```

### 注意事项

- **综合页（`/trending?since=weekly`）不可靠**：该页面有时是动态加载（Turbo），初始 HTML 中不含仓库列表。必须用语言专属页，如 `/trending/python?since=weekly`。
- **推荐抓取的语言**：python, typescript, javascript, rust, go — 覆盖大多数主流项目。
- **Windows curl 路径**：不要用 `curl` 裸命令（Python subprocess 可能找不到），用绝对路径 `C:\Program Files\Git\mingw64\bin\curl.exe`。
- **去重**：同一项目可能出现在多个语言页（如一个项目同时用 Rust 和 Python），按 full_name 去重。
- **过滤 sponsors/**：GitHub Trending 包含赞助商链接如 `sponsors/chopratejas`，这些不是仓库，需要过滤掉。

## 方法二：GitHub Search API

用于按关键词定向搜索（如找特定领域的项目）。缺点是未认证时只有 60 次/小时配额，带 `GITHUB_TOKEN` 可提升到 5000 次/小时。

```python
import urllib.request, json

def search_repos(query, sort="stars", per_page=15):
    q = urllib.parse.quote(query)
    url = f"https://api.github.com/search/repositories?q={q}&sort={sort}&per_page={per_page}"
    req = urllib.request.Request(url, headers={"User-Agent": "Hermes"})
    data = json.loads(urllib.request.urlopen(req, timeout=15).read())
    return data.get("items", [])
```

## 推荐分类体系

爬取到项目后按以下类别分组：
- **AI/LLM** — agent, llm, gpt, rag, claude, openai, langchain, vector, embedding, inference
- **开发工具** — cli, tool, framework, sdk, api, plugin, editor, compiler, debug, terminal
- **效率工具** — obsidian, note, knowledge, productivity, automation, workflow, dashboard
- **Web/前端** — web, react, vue, css, ui, component, tailwind, frontend
- **数据/数据库** — data, database, sql, analytics, visualization, chart, postgres
- **Agent Skill** — skill, mcp, hermes, claude code, codex

## 定时推送（cron job）

用 cronjob 创建每周一 8:00 自动推送的 no_agent 任务：

```python
cronjob(
    action="create",
    name="每周GitHub热门项目推送",
    schedule="0 8 * * 1",
    no_agent=True,
    script="weekly_trending.py"
)
```

脚本放在 `~/AppData/Local/hermes/scripts/weekly_trending.py`，输出纯文本 Markdown 报告（无 agent 处理，脚本输出即最终消息）。
