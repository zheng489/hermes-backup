---
name: a-share-daily-review
description: A股每日复盘 — 数据采集、个股抓取、五步流水线复盘撰写。面向短线龙头战法交易者。
tags:
  - A股
  - 复盘
  - 东方财富API
  - 短线交易
category: finance
---

# A股每日复盘工作流

## 触发条件

用户要求：出A股复盘 / 写收盘总结 / 今日市场回顾。

先运行脚本来获取最新数据。不要直接写——必须先拉数据，数据驱动分析。

## 数据采集脚本

脚本位于 `~/AppData/Local/hermes/scripts/a_share_recap.py`，通过东方财富公开API抓取：

| 数据项 | API端点 | 说明 |
|--------|---------|------|
| 五大指数 | `/api/qt/ulist.np/get` secids=1.000001,0.399001,0.399006,1.000688,1.000300 | fields=f2,f3,f4,f12,f14,f15,f16,f17,f18 |
| 涨跌家数 | 同上ulist API | 上证f104=上涨, f105=下跌; 深证f104=上涨, f105=下跌 |
| 行业板块 | `/api/qt/clist/get` fs=m:90+t:2 | pz=80取全部, Python排序(f3 reverse) |
| 概念板块 | `/api/qt/clist/get` fs=m:90+t:3 | 同上Python排序 |
| 北向资金 | `/api/qt/stock/fflow/kline/get` | klines最后一条, 单位元/1e8=亿 |

### 重要：API排序坑
东方财富clist API的po/sort参数对行业板块端点了无效（返回顺序固定）。**必须拉取全部数据后在Python中排序**：
```python
items.sort(key=lambda x: x.get("f3", 0), reverse=True)  # 涨幅榜
items.sort(key=lambda x: x.get("f3", 0))  # 跌幅榜
```

### 个股数据抓取
获取领涨板块的强势个股，需要知道板块BK代码：

```python
# 1. 获取板块代码
all_bk = fetch("/api/qt/clist/get?pn=1&pz=80&fs=m:90+t:2&fields=f12,f14")

# 2. 用BK代码查询成分股
stks = fetch(f"/api/qt/clist/get?pn=1&pz=5&po=0&fs=b:{bk_code}&fields=f12,f14,f2,f3,f4,f5,f6,f18,f20")
```

从top_sectors前3-5个板块，各取涨幅前3个股，用于撰写"强势个股点评"章节。

## 复盘撰写框架（五步流水线）

必须按用户的五步框架写，不可跳步。每个观点必须有数据支撑。

### 第一步：大盘量能
- 五大指数涨跌幅 + 最高/最低
- 全市场涨跌家数比（上证+深证合计）
- 判断是普涨/分化/普跌

### 第二步：主线与题材
- 行业板块涨幅TOP5 + 跌幅TOP5（Python排序后的数据）
- 概念板块TOP5分析
- 判断题材生命周期：启动/发酵/高潮/分歧/退潮
- 明确说出资金流动方向（从X板块流向Y板块）

### 第三步：强势个股与连板梯队
- 从top_sectors前3个板块的领涨股中详细点评
- 每只个股至少写：涨幅、最新价、是否涨停、板块地位、量能规模
- 连板高度判断、梯队完整性分析

### 第四步：资金与消息
- 北向资金净流入/流出分析
- 资金流向推演

### 第五步：缠论视角 + 明日预测
- 各指数当前中枢位置分析
- 是否有背驰信号
- 明日走势三种分类（最强/中性/最弱）+ 概率评估
- 明确写出预测观点（用户要求"要有明天的预测"）

### 明日策略
- 情绪周期定位（冰点/启动/发酵/高潮/分歧/退潮）
- 建议仓位（按交易手册的仓位规则）
- 关键观察点位
- 风险提示

## 用户偏好

- **用户是短线龙头战法实盘交易者**。复盘必须围绕主线题材+空间龙头+情绪周期展开
- **要求面面俱到**：不要笼统概括，每个点要展开
- **要求强势个股点评**：要具体到个股名称、涨幅、量能、板块地位
- **要求明日预测**：给出三种分类+每个的概率
- **要求包含缠论视角**：中枢位置、背驰信号
- **每个观点要有数据支撑**：不写空话
- **客观平实**：不夸张虚假，用词克制
- **必须附上消息面**：不能留空或写"因网络搜索不可用"。用curl直接爬同花顺/东方财富/Sina新闻头条填充消息面。消息面新闻标题必须与当日数据吻合，逐条分析对市场的影响。

## 文件保存规则

**所有复盘文件（盘前+盘后）必须保存到：**
```
E:\Obsidian\Obsidian Vault\股票\复盘\
```

**文件名格式：**
- 盘前复盘：`A股盘前复盘_YYYY-MM-DD.md`
- 盘后复盘：`A股盘后复盘_YYYY-MM-DD.md`

**禁止**保存到 `知识库\` 或 `Hermes记忆\` 目录下。Cron自动任务和手动操作都走这个路径。

## 前后连续性要求（强制）

**写复盘前必须做到：**
1. 先读取 `股票/复盘/` 目录下的最近一篇复盘，追踪主线演变
2. 创建"此前预判 vs 实际演变"对照表（至少4-5行）
3. 追踪题材生命周期：从哪里来到哪里去（启动→发酵→高潮→分歧→退潮）
4. 做板块前后对比：用表格对比上一日和今日的涨跌幅排行，量化说明资金流动方向
5. 评估此前预判的准确性，总结教训

## Cron定时任务与自愈机制（v5）

### 定时任务配置

```yaml
任务名: A股盘前复盘（含消息面）
调度: "0 7-22 * * 1-5"   # 工作日每小时间 7:00-22:00 各跑一次（16次/天）
脚本: a_share_recap.py     # v5 自愈版
模式: agent-driven (script产生结构化数据 → AI agent撰写复盘)
交付: origin               # 自动推送到当前对话
保存路径: 股票/复盘/A股盘前复盘_{{DATE}}.md
```

### 自愈机制设计原理

**问题：** 调度器非持久进程，Gateway离线时调度器停止。恢复后超过2小时宽限期的执行窗口被跳过。

**解决方案：脚本自身维护状态跟踪 + 补缺能力**

#### 状态文件

脚本在 `~/.hermes/scripts/a_share_state.json` 维护状态：

```json
{
  "last_date": "2026-06-12",
  "processed_dates": ["2026-06-09", "2026-06-12"]
}
```

#### 执行逻辑

```
脚本运行 →
  检查状态文件 →
  ├─ 今天已处理 + 无缺失日 → 静默退出（0字节输出→调度器跳过AI）
  ├─ 今天已处理 + 有缺失日 → 采集今天数据 + 补录历史数据 → 输出完整JSON
  └─ 今天未处理 → 采集数据 → 检查缺失日 → 输出JSON
```

#### 三个关键防线

| 防线 | 机制 | 解决的问题 |
|------|------|-----------|
| 第1道 | 调度频率 `0 7-22 * * 1-5`（每天16次） | 错过一个窗口，1小时后自动补上 |
| 第2道 | 状态文件独立跟踪processed_dates | 调度器快进跳过N天？脚本自己发现缺失，输出catchup_entries |
| 第3道 | 全try/except包裹 + 永不空输出 | API超时/网络波动不导致数据空白 |

#### 补缺（catch-up）流程

当调度器因离线错过某几天的复盘后恢复时：

1. 脚本检测到 `processed_dates` 缺少某些工作日
2. 通过东方财富K线API获取缺失日期的指数历史数据
3. 在正常数据基础上追加 `catchup_dates` 和 `catchup_entries` 字段
4. Agent收到后搜索网络补全那天的板块/个股/连板数据
5. 输出完整的复盘（今日 + 每个缺失日）

### 关键设计缺陷：状态文件只跟踪脚本执行，不跟踪Agent完成

**问题：** `a_share_state.json` 的 `processed_dates` 只记录脚本是否成功输出了JSON数据，不记录agent是否成功生成了复盘文章。如果脚本运行成功（标记了processed）但agent在写复盘过程中被中断（权限收回、会话超时、模型错误等），这个日期会被永久标记为"已完成"，下次调度器不会再触发。

**6月12日实例：** 脚本成功输出数据并标记processed → agent开始写复盘 → 用户收回权限 → agent中断 → 复盘没落地 → 调度器认为12日已处理，不再触发。

**修复方案：**

1. **手动补复盘：** 从 `processed_dates` 中移除该日期，重新运行脚本，让agent重新生成。
2. **改脚本（可选长期修复）：** 在状态文件中增加 `review_completed_dates` 字段，agent完成复盘后通过API通知脚本写入该字段。调度器只在脚本执行日期和复盘完成日期同时存在时才跳过。

**紧急手动补复盘（增加第0步）：**

```bash
# 0. 先检查状态文件是否有日期标记为processed但复盘未生成
cat ~/AppData/Local/hermes/scripts/a_share_state.json
# 若目标日期在processed_dates中但复盘没出来，先移除它
# 1. 运行脚本获取数据
python ~/AppData/Local/hermes/scripts/a_share_recap.py
# 2. 把JSON交给AI agent生成复盘
```

### 常见故障排查

**症状：某天复盘没出来**

1. 先运行 `python ~/AppData/Local/hermes/scripts/a_share_recap.py` 测试脚本是否正常
2. 检查 `~/AppData/Local/hermes/scripts/a_share_state.json` 看那天是否已标记为processed
3. 如果脚本正常输出JSON但复盘没出现，检查 `~/AppData/Local/hermes/logs/agent.log` 中调度器记录
4. 如果调度器离线超过2小时，自愈机制会在下次运行时自动补上

**特别注意：状态文件只跟脚本执行，不跟Agent完成**

`a_share_state.json` 的 `processed_dates` 只记录脚本是否成功输出了JSON数据，不记录agent是否成功生成了复盘文章。如果脚本运行成功（标记了processed）但agent在写复盘过程中被中断（权限收回、会话超时、模型错误等），这个日期会被永久标记为"已完成"，下次调度器不会再触发。

**6月12日实例：** 脚本成功输出数据并标记processed → agent开始写复盘 → 用户收回权限 → agent中断 → 复盘没落地 → 调度器认为12日已处理，不再触发。

**手动补复盘步骤：**

```bash
# 1. 先检查状态文件，若目标日期在processed_dates中但复盘没出来
cat ~/AppData/Local/hermes/scripts/a_share_state.json
# 2. 从processed_dates中移除该日期
# 编辑 a_share_state.json，删掉目标日期
# 3. 运行脚本获取数据
python ~/AppData/Local/hermes/scripts/a_share_recap.py
# 4. 把JSON输出交给AI agent生成复盘
```

## 新闻采集与API回退策略

### 新闻采集（不可留空）

当 `web_search` 工具不可用时，用 `terminal` + `curl` 直接访问中国财经网站采集新闻头条：

```bash
# 同花顺 - 提取新闻alt属性（推荐，速度快）
curl -m 15 -s -L -e "https://www.10jqka.com.cn" -H "User-Agent: Mozilla/5.0" \
  "http://www.10jqka.com.cn/" | grep -oP 'alt="[^"]{10,}"'

# 东方财富新闻API
curl -m 15 -s -e "https://www.eastmoney.com" -H "User-Agent: Mozilla/5.0" \
  "https://push.eastmoney.com/api/qt/stock/notify/get?secid=1.000001"

# 新浪财经头条列表
curl -m 15 -s -L -e "https://finance.sina.com.cn" -H "User-Agent: Mozilla/5.0" \
  "https://feed.mix.sina.com.cn/api/roll/get?pageid=153&lid=2509&k=&num=15&page=1"
```

注意：财联社(cls.cn)和东方财富首页使用Next.js客户端渲染，curl只能拿到JS框架代码，新闻内容不可见。优先使用同花顺（静态HTML渲染）。

### 成交额获取（stock/get接口优于ulist）

`ulist.np` API容易触发速率限制（exit code 52），`stock/get` 接口更稳定且返回更丰富的字段：

```bash
# 上证指数 - 获取完整的行情+成交额
curl -m 15 -s -e "https://quote.eastmoney.com" -H "User-Agent: Mozilla/5.0" \
  "http://push2.eastmoney.com/api/qt/stock/get?secid=1.000001&fields=f43,f44,f45,f46,f47,f48,f57,f58,f113,f114"

# 深证成指 - 同样方法
curl -m 15 -s -e "https://quote.eastmoney.com" -H "User-Agent: Mozilla/5.0" \
  "http://push2.eastmoney.com/api/qt/stock/get?secid=0.399001&fields=f43,f44,f45,f46,f47,f48,f57,f58,f113,f114"
```

关键字段：
- f43: 当前价×1000（如403151=4031.51）
- f44: 最高价×1000
- f45: 最低价×1000
- f46: 开盘价×1000
- f47: 成交量（手）
- f48: 成交额（元） → 除以1e8得亿元
- f113: 上涨家数
- f114: 下跌家数

### 指数行情回退策略（当东方财富被限流时）

1. 冷却等待5秒以上再试
2. 换用新浪财经API（需加Referer头）：
   ```bash
   curl -m 15 -s -e "https://finance.sina.com.cn" -H "User-Agent: Mozilla/5.0" \
     "http://hq.sinajs.cn/list=s_sh000001,s_sz399001,s_sz399006"
   ```
   返回格式：`var hq_str_s_sh000001="名称,当前价,涨跌额,涨跌幅%,成交量,成交额"`
   注意：返回的编码为GBK，直接读取数字即可（中文会乱码）
3. 换用同花顺10jqka.com.cn首页（静态HTML，可grep提取数据）

### K线API限制

`push2.eastmoney.com/api/qt/stock/kline/get` 在非交易时段对历史日期的K线数据返回空数组（klines=[]），不支持补缺历史数据。不要依赖K线API获取已过去日期的指数数据。对于缺失的历史日期，只能通过新闻搜索或第三方汇总数据来补充。

## 参考

- 交易手册在 Obsidian `知识库/A股龙头短线交易体系.md`
- 复盘框架在 Obsidian `知识库/职业短线复盘框架.md`
- 数据脚本在 `~/AppData/Local/hermes/scripts/a_share_recap.py`
- 复盘文件保存在 `E:\Obsidian\Obsidian Vault\股票\复盘\`
- cron定时任务工作日每小时运行（7:00-22:00），自动推送对话
- 故障排查：调度器离线超过2小时会跳过执行窗口，手动补救见上方
- 东方财富API速率限制与回退策略：`references/api-limits-and-fallbacks.md`
- 复盘模板：`templates/review-template.md`
