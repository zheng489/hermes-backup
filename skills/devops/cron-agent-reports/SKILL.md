---
name: cron-agent-reports
description: 设置定时数据采集+Agent分析报告流水线 — 脚本采集结构化数据 → cron触发 → Agent分析 → 存Obsidian。适用于每日复盘、趋势报告、监控告警等场景。
tags:
  - cron
  - obsidian
  - data-pipeline
  - 报告生成
---

# Cron + Agent 报告流水线

## 适用场景

任何需要定期生成分析报告的场合：
- 每日A股复盘（本技能的主要触发场景）
- 每周GitHub趋势报告
- 每日行业新闻简报
- 定时数据监控 + 分析解读

## 架构模式

```
脚本采集数据 ──→ cron job ──→ agent分析 ──→ 存Obsidian
  (structured data)       (interprets + writes)   (知识库/)
```

## 关键原则

### 1. 数据采集与Agent分析分离
- **脚本**负责数据采集：干净的结构化输出（JSON），只做数字和事实
- **Agent**负责解读分析：结合用户框架做判断，写文笔
- cron job 用 `script=<文件名>` + `prompt=` 组合，脚本stdout注入为 `{{SCRIPT_OUTPUT}}`

### 2. 脚本存放在 `~/AppData/Local/hermes/scripts/`
- `.py` 文件用系统Python运行（Windows上注意路径兼容）
- 脚本必须只输出到stdout，不要写文件（除非有特殊缓存需求）
- 输出格式推荐JSON，agent可以直接解析

### 3. Agent prompt 三大要素
1. 数据注入：`{{SCRIPT_OUTPUT}}` 替换为脚本stdout
2. 用户框架：在prompt中写明用户的分析体系（如情绪周期、龙头分类等）
3. 输出格式：明确markdown结构、文件路径、命名规范

### 4. 输出到Obsidian
- 文件路径统一：`C:\Users\郑\Documents\Obsidian Vault\知识库\`
- 命名规范：`报告类型_YYYY-MM-DD.md`
- agent直接 `write_file` 写入

### 5. 定时调度
- 交易日/工作日运行用 cron 表达式：`0 16 * * 1-5`（周一至周五16:00）
- 每日运行：`0 16 * * *`
- 盘前复盘设 `0 8 * * 1-5`（8:00，开盘前90分钟，方便抓隔夜消息）
- A股15:00收盘，盘后复盘设16:00留数据处理时间

### 6. 复杂报告：Agent自主数据补充（第0步）
对于需要深度分析的复盘（如A股盘前复盘），不能只依赖脚本数据。agent必须在prompt执行流程中：
1. 先解析脚本输出的结构化数据
2. 再用terminal+Python查询补充数据（板块BK代码、领涨个股、连板高度等）
3. 搜索消息面（美股、政策、行业催化）
4. 整合所有数据后写报告

这种"脚本预采集 + agent自主补充"的模式比全塞进脚本更灵活。

## Pitfalls

- **Windows Python路径问题**：脚本中要用 `os.path.expanduser("~")` 获取用户目录，不要硬编码 `/tmp/` 或 `/c/Users/`
- **中文路径**：脚本路径中如果有中文字符，在 git-bash 和 Windows Python 间传递时要用 MSYS2 兼容路径
- **东方财富API**：
  - 免费接口有时限流，脚本要加 `try/except`
  - 行业板块API的 `po`/`sort` 参数可能不生效（接口返回固定顺序），必须用 Python 本地排序
  - 指数API的 `f8`/`f9` 并非涨跌家数，正确字段是 `f104`（上涨）和 `f105`（下跌）
  - 指数API的 `f20` 是总市值而非成交额（上证约66万亿）
  - 北向API深股通数据为累计值，可能显示负数，以 `parts[5]`（官方合计净额）为准
  - 板块成分股查询：先查BK代码，再用 `fs=b:{BK_CODE}` 获取领涨股
  - 全市场个股查询用 `fs=m:0`（返回31044+只股），不能用 `fs=m:0+t:6`（仅1638只）
- **涨跌家数**：东方财富指数接口返回的 `f104`/`f105` 是int
- **第一次运行**：创建后可以用 cronjob(action='run', job_id='xxx') 手动测试
- **prompt长度**：用户框架说明越具体越好，agent写得越准。对于有固定框架的用户，把框架硬编码在prompt中
- **script路径**：脚本必须放在 `~/AppData/Local/hermes/scripts/` 目录下才能被cron自动发现
- **prompt中带搜索任务**：如果agent需要联网查消息，在cron job的 `enabled_toolsets` 中加入 `"web"`

## 参考文件

- `references/a-share-recap.md` — A股每日复盘的具体实现（API来源、数据字段、prompt结构、复盘格式）
