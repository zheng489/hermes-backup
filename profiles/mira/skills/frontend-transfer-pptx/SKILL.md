---
name: frontend-transfer-pptx
description: Convert frontend-slides HTML decks into fully editable PPTX and Keynote files using python-pptx — every text box, card, and table is a native editable shape, NOT an embedded image. Use whenever the user has an HTML presentation built with the frontend-slides skill (typically `<section class="slide">` structure with viewport-fit content) and wants to export it to PowerPoint, Keynote, or both. Trigger on phrases like "convert to PPT", "导出 PPT", "export to keynote", "转成可编辑的 PPT", "make this slides editable in PowerPoint", "html to pptx", "transfer slides to office format", or any request to turn an HTML deck into Office/iWork. Always ask the user upfront which format(s) they want before generating. Works on macOS and Windows; Keynote conversion requires macOS.
---

# frontend-transfer-pptx

把 `frontend-slides` skill 生成的 HTML 演示稿，转成**完全可编辑**的 PPTX 和 Keynote 文件 —— 所有文字、卡片、表格都是 PowerPoint/Keynote 的原生形状，可以直接点击编辑。

## Why this skill exists

任何「自动 HTML→PPT 转换工具」（LibreOffice、Pandoc、Marp、各种在线服务）输出的结果都不可用 —— 因为 CSS Grid、Flexbox、clamp()、SVG、渐变背景这些 web 原生能力，PPT 的形状盒子模型对不上。

唯一能保证质量的做法是用 `python-pptx` **一张一张重建** slide。这个 skill 把这套做法的所有 know-how 固化下来：颜色常量、字体回退、helper 函数库、SVG 渲染流程、Keynote 导出脚本。

## Prerequisites

```bash
pip install python-pptx
```

需要的系统工具：
- **Chrome / Chromium**（用于 SVG 预渲染）
- **Keynote**（仅 macOS，且仅当用户要 .key 文件时）

## 触发后的第一件事：问用户要哪种格式

**这是 skill 的核心交互**。在动手之前，用 AskUserQuestion 工具问用户：

> 要导出哪种格式？
> 
> - **PPTX**（Microsoft PowerPoint）
> - **Keynote**（Apple Keynote）
> - **两个都要**

注意事项：
- 检测当前 OS：如果是 Windows / Linux，告知用户 Keynote 转换需要 macOS。允许用户继续生成 PPTX —— 然后说明 .pptx 可以在任何机器上由 Keynote 手动 Save As 成 .key
- 默认只生成用户明确要的，不要"两个都顺手做了"

判断 OS 用 `python3 -c "import platform; print(platform.system())"`，返回 `Darwin` 是 macOS，`Windows` 是 Windows，`Linux` 是 Linux。

## 工作流总览

```
┌─────────────────────────────────────────────────────────┐
│ 1. 问用户要 PPTX / Keynote / 两个都要                   │
│ 2. 读 index.html，识别 slide 结构与图片 / SVG           │
│ 3. 用 scripts/render_svgs.py 把 SVG 渲染成 PNG          │
│ 4. 复制 assets/builder_template.py 到项目目录           │
│ 5. 在 template 里为每张 slide 写 builder 函数           │
│    （参考 references/slide_patterns.md 里的范本）       │
│ 6. 运行 builder 生成 .pptx                              │
│ 7. 验证：用 scripts/verify_pptx.py 检查页数 + 内容      │
│ 8. (mac + 用户要 keynote) 用 scripts/pptx_to_keynote.sh │
└─────────────────────────────────────────────────────────┘
```

## 详细步骤

### Step 1 — 问用户要哪个格式

见上方「触发后的第一件事」。

### Step 2 — 读取 HTML 结构

用 Read / Grep 工具读 `index.html`（或用户指定的 HTML 文件），统计：

```bash
# slide 数量
grep -c '<section class="slide' index.html

# 是否有 SVG
grep -c '<svg' index.html

# 引用的图片
grep -oE 'src="images/[^"]+"' index.html | sort -u
```

把每张 slide 的内容浏览一遍，注意识别 slide 类型（cover / TOC / divider / content / table / image / SVG）。`references/slide_patterns.md` 里有每种类型的特征和对应的 builder 范本。

### Step 3 — 渲染 SVG 为 PNG

把 `scripts/render_svgs.py` 复制到项目目录运行：

```bash
cp ~/.claude/skills/frontend-transfer-pptx/scripts/render_svgs.py .
python3 render_svgs.py index.html export_svg/
```

输出 `export_svg/svg_NN_*.png`，每个 PNG ≈ 1920px 宽。

### Step 4 — 创建 builder 脚本

复制 template：

```bash
cp ~/.claude/skills/frontend-transfer-pptx/assets/builder_template.py build_editable.py
```

template 已经包含：
- 颜色常量（温暖治愈色板，详见 `references/color_palette.md`）
- 字体常量（macOS / Windows 自动回退）
- 完整 helper 函数库（`add_text` / `add_runs` / `add_card` / `add_marker` / `build_table` / `add_pretty_list` / `build_part_divider` / `header_block`）
- 标准布局常量（PAD_L, CONTENT_X, MAIN_Y 等）
- 一个空的 `SLIDES = []` 列表，等你填入 builder 函数

### Step 5 — 为每张 slide 写 builder 函数

这是工作量最大的一步。**核心原则**：

1. **逐张 slide 处理**，不要批量。每张 slide 一个函数 `def slide_NN_短描述()`。
2. **复用 helper**，不要从零写形状代码。
3. **参考 `references/slide_patterns.md`**，里面对每种 slide 类型（封面 / 目录 / 章节分隔 / 时间轴 / 卡片网格 / 对比 / 表格 / 图文左右 / 阶梯 / 图片中心 / SVG 中心）都有可复用的代码骨架。
4. **接受 ~85% 视觉还原度** —— 不要追求像素级一致。PPT 没有 CSS Grid/Flexbox/clamp/text-wrap:pretty/box-shadow，强行还原会写出几千行代码。

写完后把所有函数加到 `SLIDES = [slide_01_cover, slide_02_toc, ...]` 列表里。

### Step 6 — 运行 builder

```bash
python3 build_editable.py
# 输出：[项目名]-editable.pptx
```

### Step 7 — 验证

```bash
python3 ~/.claude/skills/frontend-transfer-pptx/scripts/verify_pptx.py [项目名]-editable.pptx --expect-slides 31
```

验证脚本会检查：
- slide 数量是否符合预期
- 每张 slide 至少有 1 个 shape（不是空白页）
- 总 shape 数 / 总文字数（粗略对比 HTML 的元素密度）
- 文件能否被 python-pptx 重新打开

### Step 8 — 转 Keynote（仅 macOS，仅当用户要）

```bash
bash ~/.claude/skills/frontend-transfer-pptx/scripts/pptx_to_keynote.sh \
  [项目名]-editable.pptx [项目名]-editable.key
```

脚本会用 AppleScript 让 Keynote 在后台打开 PPTX 然后另存为 .key。

## 不要做的事

- ❌ **不要尝试自动转换工具**（LibreOffice headless、pandoc、Marp）—— 都不靠谱，CJK 字体经常崩。
- ❌ **不要把 slide 当图片插入 PPT** —— 用户明确要的是可编辑版。如果用户要图片版本，让他用 Chrome 直接 print to PDF，不要用这个 skill。
- ❌ **不要试图把 SVG 路径转成 PPT 形状** —— 直接渲染成 PNG 嵌入。
- ❌ **不要为一张 slide 写超过 100 行代码** —— 如果代码膨胀，要么是你在和 PPT 的限制抗争（接受妥协），要么是 helper 没用对（回去看 references）。

## 允许的视觉妥协

PPT 不支持的特性、对应的妥协策略：

| HTML/CSS 特性 | PPT 妥协 |
|---|---|
| 渐变背景（linear-gradient） | 简化为纯色（取中间色） |
| `clamp()` 响应式字号 | 固定 pt 值（参考桌面显示） |
| `text-wrap: pretty` 防孤行 | 不支持，文字可能单字换行 |
| `box-shadow` | 跳过，靠 border 区分层次 |
| CSS Grid / Flexbox | 用绝对定位（Inches）+ 手动计算 |
| 圆角弧度（border-radius: 14px） | python-pptx 圆角形状（adjustments[0] = 0.06 较小圆角） |
| `filter: blur()`（装饰 blob） | 跳过 |
| 自定义 SVG | 预渲染 PNG 嵌入 |

## 关键文件索引

- `assets/builder_template.py` — 起步模板，含所有 helper
- `scripts/render_svgs.py` — SVG → PNG 渲染脚本
- `scripts/pptx_to_keynote.sh` — macOS Keynote 导出
- `scripts/verify_pptx.py` — 输出验证
- `references/slide_patterns.md` — 各类 slide 的 builder 范本（**最常查阅**）
- `references/color_palette.md` — 温暖治愈色板与其他可选主题
- `references/compatibility.md` — macOS / Windows 字体差异、PowerPoint vs Keynote 渲染差异
