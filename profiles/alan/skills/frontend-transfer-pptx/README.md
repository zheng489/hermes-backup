# frontend-transfer-pptx

一个 Claude Code skill：把 `frontend-slides` skill 生成的 HTML 演示稿转成**完全可编辑**的 PPTX 和 Keynote 文件 —— 所有文字、卡片、表格都是 PowerPoint/Keynote 的原生形状，可以直接点击编辑。

## 为什么存在这个 skill

任何「自动 HTML → PPT 转换工具」（LibreOffice、Pandoc、Marp、各种在线服务）输出的结果都不可用 —— 因为 CSS Grid、Flexbox、clamp()、SVG、渐变背景这些 web 原生能力，PPT 的形状盒子模型对不上。

唯一能保证质量的做法是用 `python-pptx` **一张一张重建** slide 为原生 PPT 元素。这个 skill 把这套做法的所有 know-how 固化下来：颜色常量、字体自动回退、helper 函数库、SVG 渲染流程、Keynote 导出脚本。

## 特性

- ✅ **完全可编辑**：文本框、卡片、圆角矩形、表格全部是 PPT 原生形状
- ✅ **跨平台**：macOS 和 Windows 字体自动回退（Songti SC / SimSun、PingFang SC / Microsoft YaHei）
- ✅ **交互式**：触发后先问用户要 PPTX、Keynote、还是都要
- ✅ **Keynote 导出**：macOS 通过 AppleScript 把 PPTX 转成 `.key`（Windows 自动跳过）
- ✅ **SVG 支持**：通过 Chrome headless 把 HTML 里的 inline SVG 预渲染成高分辨率 PNG 嵌入
- ✅ **完整 helper 库**：`add_text` / `add_runs` / `add_card` / `add_marker` / `build_table` / `add_pretty_list` / `build_part_divider` / `header_block`
- ✅ **15 种 slide 范本**：封面 / 目录 / 章节分隔 / 时间轴 / 卡片网格 / 对比 / 表格 / 图文左右 / 阶梯漏斗 / Q&A 等

## 安装

### 方式一：直接复制到 Claude Code skill 目录

```bash
git clone https://github.com/DoTheWorkNow/frontend-transfer-pptx ~/.claude/skills/frontend-transfer-pptx
```

### 方式二：克隆到任意位置，再符号链接

推荐这个方式 —— 可以在 clone 目录里直接 `git pull` / 改代码 / 提交，改动立刻生效：

```bash
git clone https://github.com/DoTheWorkNow/frontend-transfer-pptx ~/Documents/GitHub/frontend-transfer-pptx
ln -s ~/Documents/GitHub/frontend-transfer-pptx ~/.claude/skills/frontend-transfer-pptx
```

### 依赖

```bash
pip install python-pptx
```

可选：
- **Chrome / Chromium**（用于 SVG 预渲染，macOS / Windows / Linux 都支持）
- **Keynote**（仅 macOS，且仅当你要输出 `.key` 文件时）

## 使用

装完之后，在任意 `frontend-slides` 项目目录里启动 Claude Code，告诉它：

```
帮我把这个 HTML 转成可编辑的 PPT，我要发给同事继续修改
```

或者英文：

```
I need to send this HTML slide deck to my boss as an editable PowerPoint file
```

Claude Code 会自动触发这个 skill，先问你要哪种格式（PPTX / Keynote / 都要），然后：

1. 读 `index.html` 识别 slide 结构
2. 用 `scripts/render_svgs.py` 把 HTML 里的 inline SVG 渲染成 PNG
3. 复制 `assets/builder_template.py` 到项目目录
4. 根据 `references/slide_patterns.md` 的 15 种范本，为每张 slide 写 builder 函数
5. 运行生成 `[项目名]-editable.pptx`
6. 用 `scripts/verify_pptx.py` 验证页数 + 内容完整性
7. （可选）用 `scripts/pptx_to_keynote.sh` 转成 `.key`

## 输入要求

这个 skill 严格针对 `frontend-slides` skill 生成的 HTML，典型结构：

```html
<section class="slide">
    <h1>...</h1>
    <p>...</p>
</section>
<section class="slide">
    ...
</section>
```

每张 slide 是一个 `<section class="slide">`，填满 viewport（16:9 推荐）。

## 视觉妥协

PPT 没有 CSS Grid/Flexbox/clamp()/text-wrap: pretty，强行还原会写出几千行代码。实际重建视觉与 HTML 约 **85% 一致**：

| HTML/CSS 特性 | PPT 妥协 |
|---|---|
| 渐变背景 | 简化为纯色 |
| `clamp()` 响应式字号 | 固定 pt 值 |
| `text-wrap: pretty` | 不支持 |
| `box-shadow` | 跳过 |
| CSS Grid / Flexbox | 绝对定位（Inches）手动计算 |
| 自定义 SVG | Chrome 预渲染 PNG |

但：**所有文字都是可编辑的文本框，所有卡片都是可改色改形状的原生矩形，所有表格都是原生 PPT Table。** 这是 trade-off，不是 bug。

## 目录结构

```
frontend-transfer-pptx/
├── SKILL.md                  Skill 入口 · 工作流总览 + 触发规则
├── scripts/
│   ├── render_svgs.py        HTML → PNG SVG 渲染（Chrome headless）
│   ├── pptx_to_keynote.sh    macOS AppleScript · PPTX → .key
│   └── verify_pptx.py        页数 + shape 数 + 内容占位符验证
├── assets/
│   └── builder_template.py   self-contained python-pptx 模板
│                              （含颜色/字体/布局常量 + 10 个 helper）
└── references/
    ├── slide_patterns.md     15 种 slide 类型的 builder 代码骨架
    ├── color_palette.md      默认温暖治愈色板 + 3 套备选主题
    └── compatibility.md      macOS/Windows/Linux 字体回退、PPT vs Keynote 差异
```

## 配套 skill

这个 skill 依赖于 `frontend-slides` skill 生成的 HTML 作为输入。如果你还没有这个输入 skill，推荐流程是：

1. 用 `frontend-slides` 从零/从 PowerPoint 文件生成 HTML 演示稿
2. 用 `frontend-transfer-pptx`（本 skill）把那个 HTML 转回可编辑的 Office/iWork 格式

## 开发迭代

Skill 的核心文件是 `SKILL.md`，修改后 Claude Code 下次启动会自动重新加载。

调试流程：

```bash
# 本地测试 builder 模板的语法
python3 -c "
import importlib.util
spec = importlib.util.spec_from_file_location('b', 'assets/builder_template.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
print('ok')
"

# 对已有 pptx 跑验证脚本
python3 scripts/verify_pptx.py /path/to/your.pptx --expect-slides 31
```

## License

TODO: 添加一个 license（推荐 MIT 或 Apache-2.0）
