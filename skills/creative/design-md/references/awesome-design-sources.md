# awesome-design-md — 真实品牌 DESIGN.md 示例合集

项目: https://github.com/VoltAgent/awesome-design-md  
Stars: 89,590+  
描述: Curated collection of DESIGN.md analysis by developer focused websites.

## 用途

当一个项目需要 DESIGN.md 文件时，可以从这个仓库中寻找风格相近的品牌作为起点，而不是从零撰写。

## 数据

- 73 个 DESIGN.md 文件（持续增长）
- 覆盖主流开发者工具/品牌的设计系统
- 每个文件包含颜色、排版、组件等完整 token 定义

## 使用方式

```bash
# 克隆仓库
git clone --depth 1 https://github.com/VoltAgent/awesome-design-md.git

# 浏览可用设计（注意路径是 design-md/ 下的品牌目录）
ls awesome-design-md/design-md/

# 复制一个作为起点
cp awesome-design-md/design-md/<brand>/DESIGN.md ./DESIGN.md
```

### 本机位置

已克隆到 `D:\awesome-design-md\`

```bash
# 直接浏览
ls /d/awesome-design-md/design-md/

# 复制特定品牌
cp /d/awesome-design-md/design-md/linear.app/DESIGN.md ./DESIGN.md
```

### 可用品牌（74 个）

airbnb, airtable, apple, binance, bmw, bmw-m, bugatti, cal, claude, clay, clickhouse, cohere, coinbase, composio, cursor, dell-1996, elevenlabs, expo, ferrari, figma, framer, hashicorp, hp, ibm, intercom, kraken, lamborghini, linear.app, lovable, mastercard, meta, minimax, mintlify, miro, mistral.ai, mongodb, nike, nintendo-2001, notion, nvidia, ollama, opencode.ai, pinterest, playstation, posthog, raycast, renault, replicate, resend, revolut, runwayml, sanity, sentry, shopify, slack, spacex, spotify, starbucks, stripe, supabase, superhuman, tesla, theverge, together.ai, uber, vercel, vodafone, voltagent, warp, webflow, wired, wise, x.ai, zapier

## 关联

- 配合 `design-md` skill 的 lint/diff/export 工作流使用
- 与 `popular-web-designs` skill 中的 54 套设计系统互补（前者是 HTML/CSS 实现，后者是 DESIGN.md token 定义）
- 与 `claude-design` skill 配合：选一个 DESIGN.md → 告诉 agent "build me a page that looks like this"
