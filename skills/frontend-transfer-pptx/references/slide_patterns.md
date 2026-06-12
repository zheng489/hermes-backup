# Slide Patterns 参考

每种 frontend-slides slide 类型对应的 python-pptx builder 代码骨架。复制粘贴到 `build_editable.py` 里改写就行。

## 目录

1. [封面页（Cover）](#1-封面页)
2. [目录页（TOC）](#2-目录页)
3. [章节分隔页（Part Divider）](#3-章节分隔页)
4. [时间轴（Timeline）](#4-时间轴)
5. [卡片网格（Card Grid 2/3/4 列）](#5-卡片网格)
6. [对比布局（Compare 左右对照）](#6-对比布局)
7. [带 marker 的列表（Pretty List）](#7-带-marker-的列表)
8. [图文左右布局（Split Layout）](#8-图文左右布局)
9. [双图并排（Figure Duo）](#9-双图并排)
10. [中心图片（Image Hero）](#10-中心图片)
11. [中心 SVG（SVG Hero）](#11-中心-svg)
12. [原生表格（Native Table）](#12-原生表格)
13. [双表并排（Two Tables）](#13-双表并排)
14. [阶梯漏斗（Stairs / Funnel）](#14-阶梯漏斗)
15. [Q & A 结尾页](#15-q--a-结尾页)

---

## 1. 封面页

HTML 特征：`<section class="slide slide-cover">` · 居中 hero 标题 · 大字号

```python
def slide_01_cover():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, CREAM)
    # 顶部装饰小字
    add_text(s, 0, 2.4, SLIDE_W_INCHES, 0.4,
             '———   INSIGHT  ·  DRIVEN  ·  GROWTH   ———',
             size=14, color=SAGE_DEEP, italic=True,
             font=FONT_LATIN, align=PP_ALIGN.CENTER)
    # 主标题（混合粗体 + 斜体强调色）
    add_runs(s, 0, 2.9, SLIDE_W_INCHES, 1.5,
             [
                 {'text': '主标题前半', 'size': 76, 'font': FONT_SERIF,
                  'color': INK, 'bold': True},
                 {'text': '强调词', 'size': 76, 'font': FONT_SERIF,
                  'color': SAGE_DEEP, 'bold': True, 'italic': True},
             ],
             align=PP_ALIGN.CENTER)
    # 副标题
    add_text(s, 0, 4.7, SLIDE_W_INCHES, 0.6, '副标题文字',
             size=24, color=INK_SOFT, font=FONT_SERIF, align=PP_ALIGN.CENTER)
    # 装饰短线
    add_hline(s, 6.27, 5.55, 0.8, color=CORAL, pt=2)
    # 底部 meta
    add_text(s, 0, 5.95, SLIDE_W_INCHES, 0.4,
             '培训人 · 张三          ·          2026 年 4 月',
             size=14, color=INK_MUTE, font=FONT_SANS, align=PP_ALIGN.CENTER)
```

---

## 2. 目录页

```python
def slide_02_toc():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, CREAM)
    add_eyebrow(s, 1.4, 0.7, 'contents')
    add_text(s, 1.4, 1.05, 5, 0.85, '目  录',
             size=42, color=INK, bold=True, font=FONT_SERIF)
    add_hline(s, 1.45, 2.0, 0.8, color=SAGE, pt=2)

    items = [
        ('01', '第一章标题', '第一章副标题'),
        ('02', '第二章标题', '第二章副标题'),
        # ...
    ]
    cy = 2.55
    for num, title, desc in items:
        add_card(s, 1.4, cy, 10.6, 0.78, fill=PAPER)
        add_text(s, 1.65, cy + 0.16, 1.2, 0.5, num,
                 size=28, color=SAGE, italic=True, font=FONT_LATIN)
        add_text(s, 2.95, cy + 0.13, 8, 0.35, title,
                 size=18, color=INK, bold=True, font=FONT_SERIF)
        add_text(s, 2.95, cy + 0.43, 8.5, 0.3, desc,
                 size=11, color=INK_MUTE, font=FONT_SANS)
        add_text(s, 11.55, cy + 0.18, 0.4, 0.4, '→',
                 size=18, color=CORAL)
        cy += 0.88
```

---

## 3. 章节分隔页

HTML 特征：`<section class="slide slide-divider">` · 巨型斜体 part 数字 · 章节标题

直接调用 helper：

```python
def slide_03_part1():
    build_part_divider(
        '01',                          # 章节号
        'part one',                    # 英文 eyebrow
        '第一部分标题',                 # 中文标题
        '第一行描述\n第二行描述'         # 副描述（支持 \n）
    )
```

---

## 4. 时间轴

HTML 特征：3-5 个横向卡片 + 中间一条横线表示时间流向

```python
def slide_04_timeline():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, CREAM)
    header_block(s, 'chapter X · slide Y', '主标题', '副标题')

    nodes = [
        ('2013', '节点 1 标题', '节点 1 描述...'),
        ('2014—16', '节点 2 标题', '节点 2 描述...'),
        ('2017', '节点 3 标题', '节点 3 描述...'),
    ]
    cw = 3.85
    cy = MAIN_Y + 0.5
    for i, (year, title, desc) in enumerate(nodes):
        cx = CONTENT_X + i * (cw + 0.13)
        add_card(s, cx, cy, cw, 1.7, fill=PAPER)
        # 年份用 Latin italic
        add_text(s, cx + 0.2, cy + 0.18, cw - 0.4, 0.4, year,
                 size=20, color=SAGE_DEEP, italic=True,
                 font=FONT_LATIN, bold=True)
        add_text(s, cx + 0.2, cy + 0.6, cw - 0.4, 0.4, title,
                 size=13, color=INK, bold=True, font=FONT_SERIF)
        add_text(s, cx + 0.2, cy + 0.95, cw - 0.4, 0.6, desc,
                 size=11, color=INK_SOFT, font=FONT_SANS, line_spacing=1.4)
```

> 💡 PPT 不能很自然地画"节点之间的连接线"。如果原 HTML 有视觉时间轴，可以：(a) 接受没有连接线；(b) 在 SVG slide 处理一样把它当作 SVG 渲染。

---

## 5. 卡片网格

### 3 列卡片（最常见）

```python
def slide_05_three_cards():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, CREAM)
    header_block(s, 'eyebrow', '主标题', '副标题')

    cards = [
        ('A', '卡片 1 标题', 'label-1', '描述...', SAGE_SOFT, SAGE_DEEP),
        ('B', '卡片 2 标题', 'label-2', '描述...', CORAL_SOFT, CORAL),
        ('C', '卡片 3 标题', 'label-3', '描述...', GOLD_SOFT, GOLD),
    ]
    cw = 3.85
    cy = MAIN_Y + 0.3
    for i, (mk, title, en, desc, bg, fg) in enumerate(cards):
        cx = CONTENT_X + i * (cw + 0.13)
        add_card(s, cx, cy, cw, 3.2, fill=PAPER)
        add_marker(s, cx + 0.25, cy + 0.25, mk, bg=bg, color=fg, size=14)
        add_text(s, cx + 0.25, cy + 0.78, cw - 0.4, 0.3, en,
                 size=10, color=fg, italic=True, font=FONT_LATIN)
        add_text(s, cx + 0.25, cy + 1.08, cw - 0.4, 0.5, title,
                 size=22, color=INK, bold=True, font=FONT_SERIF)
        add_text(s, cx + 0.25, cy + 1.65, cw - 0.4, 1.4, desc,
                 size=12, color=INK_SOFT, font=FONT_SANS, line_spacing=1.5)
```

### 4 列卡片（2×2 网格）

```python
def slide_05_four_cards():
    cards = [
        ('A', '卡片 1', 'label-1', '描述...', SAGE_SOFT, SAGE_DEEP),
        ('B', '卡片 2', 'label-2', '描述...', CORAL_SOFT, CORAL),
        ('C', '卡片 3', 'label-3', '描述...', GOLD_SOFT, GOLD),
        ('D', '卡片 4', 'label-4', '描述...', SAGE_SOFT, SAGE_DEEP),
    ]
    cw, ch = 5.85, 1.95
    positions = [(0.7, MAIN_Y + 0.1), (6.78, MAIN_Y + 0.1),
                 (0.7, MAIN_Y + 2.25), (6.78, MAIN_Y + 2.25)]
    for (cx, cy), (mk, t, en, desc, bg, fg) in zip(positions, cards):
        add_card(s, cx, cy, cw, ch, fill=PAPER)
        add_marker(s, cx + 0.25, cy + 0.2, mk, bg=bg, color=fg, size=12)
        add_text(s, cx + 0.95, cy + 0.22, cw - 1.1, 0.3, en,
                 size=10, color=fg, italic=True, font=FONT_LATIN)
        add_text(s, cx + 0.25, cy + 0.7, cw - 0.4, 0.45, t,
                 size=16, color=INK, bold=True, font=FONT_SERIF)
        add_text(s, cx + 0.25, cy + 1.18, cw - 0.4, 0.7, desc,
                 size=11, color=INK_SOFT, line_spacing=1.4)
```

---

## 6. 对比布局

HTML 特征：左右两个 `.compare-col`，中间 VS

```python
def slide_06_compare():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, CREAM)
    header_block(s, 'eyebrow', '认清战场', '副标题')

    card_y, card_h = MAIN_Y, 3.4

    # 左：负面 / 旧方案
    add_card(s, 0.7, card_y, 5.85, card_h, fill=PAPER, top_accent=INK_MUTE)
    add_text(s, 0.95, card_y + 0.22, 5.4, 0.3, '左侧标签',
             size=11, color=INK_MUTE, italic=True, font=FONT_LATIN)
    add_text(s, 0.95, card_y + 0.55, 5.4, 0.5, '左侧主标题',
             size=22, color=INK, bold=True, font=FONT_SERIF)
    left_items = [
        ('label1', '内容1'), ('label2', '内容2'), ('label3', '内容3'),
    ]
    iy = card_y + 1.4
    for label, content in left_items:
        add_runs(s, 0.95, iy, 5.4, 0.55,
                 [{'text': '· ', 'size': 14, 'color': SAGE, 'bold': True},
                  {'text': label, 'size': 13, 'color': INK, 'bold': True},
                  {'text': '：' + content, 'size': 13, 'color': INK_SOFT}],
                 line_spacing=1.35)
        iy += 0.6

    # 右：正面 / 新方案（颜色用 CORAL 区分）
    add_card(s, 6.78, card_y, 5.85, card_h, fill=PAPER, top_accent=CORAL)
    # ...同上结构

    # 底部金句
    add_quote(s, CONTENT_X, 6.1, CONTENT_W, 0.85,
              '底部金句文字。',
              accent=CORAL, italic=True, size=18, align=PP_ALIGN.CENTER)
```

---

## 7. 带 marker 的列表

HTML 特征：`<ul class="pretty-list">` · 每行有圆形 marker

```python
def slide_07_pretty_list():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, CREAM)
    header_block(s, 'eyebrow', '主标题', '副标题')

    items = [
        ('1', '要点 1 标题', '要点 1 内容描述...'),
        ('2', '要点 2 标题', '要点 2 内容描述...'),
        ('3', '要点 3 标题', '要点 3 内容描述...'),
    ]
    add_pretty_list(s, CONTENT_X, MAIN_Y + 0.5, CONTENT_W, items,
                    item_height=0.65)
```

---

## 8. 图文左右布局

HTML 特征：`<div class="split-layout">` · 左文字 + 右图片

```python
def slide_08_split():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, CREAM)
    header_block(s, 'eyebrow', '主标题', '副标题')

    # 左：文字列表
    items = [
        ('A', '要点 1', '描述...'),
        ('B', '要点 2', '描述...'),
        ('C', '要点 3', '描述...'),
        ('D', '要点 4', '描述...'),
    ]
    cy = MAIN_Y + 0.1
    for mk, label, content in items:
        bg, fg = (SAGE_SOFT, SAGE_DEEP) if mk in 'AC' else (CORAL_SOFT, CORAL)
        add_marker(s, 0.7, cy + 0.1, mk, bg=bg, color=fg, size=12)
        add_runs(s, 1.1, cy, 5.6, 0.95,
                 [{'text': label, 'size': 14, 'color': INK,
                   'bold': True, 'font': FONT_SERIF},
                  {'text': '\n' + content, 'size': 11,
                   'color': INK_SOFT, 'font': FONT_SANS}],
                 line_spacing=1.4)
        cy += 1.05

    # 右：图片卡片
    add_card(s, 7.0, MAIN_Y, 5.6, 4.5, fill=PAPER)
    add_image(s, 'images/图片名.png', 7.2, MAIN_Y + 0.2, w=5.2)
    add_text(s, 7.0, 6.7, 5.6, 0.3,
             '图片说明文字',
             size=10, color=INK_MUTE, italic=True, font=FONT_LATIN,
             align=PP_ALIGN.CENTER)
```

---

## 9. 双图并排

```python
def slide_09_two_images():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, CREAM)
    header_block(s, 'eyebrow', '主标题', '副标题')

    cw = 4.8
    gap = 0.5
    total = cw * 2 + gap
    start_x = (SLIDE_W_INCHES - total) / 2
    cy = MAIN_Y + 0.2

    add_card(s, start_x, cy, cw, 4.4, fill=PAPER)
    add_image(s, 'images/图1.png',
              start_x + (cw - 3.2) / 2, cy + 0.2, w=3.2)
    add_text(s, start_x, cy + 4.05, cw, 0.3, '图 1 说明',
             size=10, color=INK_MUTE, italic=True, font=FONT_LATIN,
             align=PP_ALIGN.CENTER)

    add_card(s, start_x + cw + gap, cy, cw, 4.4, fill=PAPER)
    add_image(s, 'images/图2.png',
              start_x + cw + gap + (cw - 3.2) / 2, cy + 0.2, w=3.2)
    add_text(s, start_x + cw + gap, cy + 4.05, cw, 0.3, '图 2 说明',
             size=10, color=INK_MUTE, italic=True, font=FONT_LATIN,
             align=PP_ALIGN.CENTER)
```

---

## 10. 中心图片

整张 slide 主要展示一张大图（如流程图、转化链路）。

```python
def slide_10_image_hero():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, CREAM)
    header_block(s, 'eyebrow', '主标题', '副标题')
    add_card(s, 0.7, MAIN_Y, 11.95, 4.4, fill=PAPER)
    add_image(s, 'images/大图.jpg', 0.95, MAIN_Y + 0.4, w=11.45)
    add_text(s, 0.7, 6.85, 11.95, 0.3, '图片说明',
             size=11, color=INK_MUTE, italic=True, font=FONT_LATIN,
             align=PP_ALIGN.CENTER)
```

---

## 11. 中心 SVG

完全等同于"中心图片"，只是图片换成 `export_svg/svg_NN_*.png`（事先用 `render_svgs.py` 渲染好）。

```python
def slide_11_svg_hero():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, CREAM)
    header_block(s, 'eyebrow', '主标题', '副标题')
    add_image(s, 'export_svg/svg_01.png', 0.7, MAIN_Y, w=11.95)
    # 如果还有底部 quote 之类，加在下面
    add_quote(s, CONTENT_X, 6.5, CONTENT_W, 0.7,
              '💡 启示文字...',
              accent=CORAL, italic=False, size=12)
```

---

## 12. 原生表格

```python
def slide_12_table():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, CREAM)
    header_block(s, 'eyebrow', '表格主标题', '副标题')

    rows = [
        ('行 1 列 1', '行 1 列 2', '行 1 列 3'),
        ('行 2 列 1', '行 2 列 2', '行 2 列 3'),
        # ...
    ]
    build_table(s, 0.7, MAIN_Y, 11.95, 4.4,
                ['列 1', '列 2', '列 3'], rows,
                col_widths=[2.0, 4.95, 5.0],
                body_size=12)
    # 可选脚注
    add_text(s, 0.7, FOOTER_Y, 12, 0.3,
             '表格脚注',
             size=10, color=INK_MUTE, italic=True, font=FONT_LATIN,
             align=PP_ALIGN.CENTER)
```

> ⚠️ **行数限制**：PPT 表格在 16:9 viewport 下，11pt 字号大约能塞 12-14 行。如果原 HTML 表格 > 14 行，**拆成两张 slide**（"上半 / 下半"），不要硬挤。

---

## 13. 双表并排

```python
def slide_13_two_tables():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, CREAM)
    header_block(s, 'eyebrow', '主标题', '副标题')

    # 左表
    add_text(s, 0.7, MAIN_Y, 6.5, 0.3, '左表标题',
             size=14, color=INK, bold=True, font=FONT_SERIF)
    add_text(s, 0.7, MAIN_Y + 0.3, 6.5, 0.3, '左表副标题',
             size=10, color=SAGE_DEEP, italic=True, font=FONT_LATIN)
    left_rows = [...]
    build_table(s, 0.7, MAIN_Y + 0.7, 6.5, 3.5,
                ['列1', '列2', '列3', '列4'], left_rows,
                col_widths=[1.1, 3.0, 1.2, 1.2], body_size=10)

    # 右表
    add_text(s, 7.4, MAIN_Y, 5.4, 0.3, '右表标题',
             size=14, color=INK, bold=True, font=FONT_SERIF)
    add_text(s, 7.4, MAIN_Y + 0.3, 5.4, 0.3, '右表副标题',
             size=10, color=SAGE_DEEP, italic=True, font=FONT_LATIN)
    right_rows = [...]
    build_table(s, 7.4, MAIN_Y + 0.7, 5.4, 3.5,
                ['列1', '列2', '列3', '列4'], right_rows,
                col_widths=[0.9, 2.7, 0.85, 0.95], body_size=10)
```

---

## 14. 阶梯漏斗

HTML 特征：`<div class="stairs">` · 4 个递增高度的卡片表示漏斗

```python
def slide_14_stairs():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, CREAM)
    header_block(s, 'eyebrow', '主标题', '副标题')

    stairs = [
        ('一转', '阶段 1', '价格 1', '描述 1', BORDER, None),
        ('二转', '阶段 2', '价格 2', '描述 2', SAGE, '35%'),
        ('三转', '阶段 3', '价格 3', '描述 3', CORAL, '80%'),
        ('四转', '阶段 4', '价格 4', '描述 4', GOLD, None),
    ]
    cw = 2.95
    base_y = MAIN_Y + 0.2
    base_h = 1.8
    for i, (n, t, price, desc, top_c, rate) in enumerate(stairs):
        cx = CONTENT_X + i * (cw + 0.07)
        h = base_h + i * 0.45  # 每个阶梯比前一个高 0.45"
        cy = base_y + (1.85 - i * 0.45)  # 顶部对齐
        add_card(s, cx, cy, cw, h, fill=PAPER, top_accent=top_c)
        add_text(s, cx + 0.18, cy + 0.18, cw - 0.36, 0.4, n,
                 size=14, color=SAGE_DEEP, italic=True,
                 font=FONT_LATIN, bold=True)
        if rate:
            add_text(s, cx + cw - 0.7, cy + 0.18, 0.6, 0.3, rate,
                     size=12, color=GOLD, italic=True, bold=True,
                     font=FONT_LATIN, align=PP_ALIGN.RIGHT)
        add_text(s, cx + 0.18, cy + 0.55, cw - 0.36, 0.45, t,
                 size=14, color=INK, bold=True, font=FONT_SERIF)
        add_text(s, cx + 0.18, cy + 1.0, cw - 0.36, 0.3, price,
                 size=11, color=CORAL, italic=True, font=FONT_LATIN, bold=True)
        add_text(s, cx + 0.18, cy + 1.3, cw - 0.36, h - 1.4, desc,
                 size=10, color=INK_SOFT, line_spacing=1.4)

    add_quote(s, CONTENT_X, 6.45, CONTENT_W, 0.75,
              '底部说明文字',
              accent=GOLD, italic=False, size=12)
```

---

## 15. Q & A 结尾页

```python
def slide_15_qa_end():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, SAND)
    add_text(s, 0, 1.4, SLIDE_W_INCHES, 0.4,
             '———   Q  ·  AND  ·  A   ———',
             size=14, color=SAGE_DEEP, italic=True, font=FONT_LATIN,
             align=PP_ALIGN.CENTER)
    add_text(s, 0, 1.95, SLIDE_W_INCHES, 1.3,
             '提  问  交  流',
             size=72, color=INK, bold=True, font=FONT_SERIF,
             align=PP_ALIGN.CENTER)
    add_text(s, 1.5, 4.2, SLIDE_W_INCHES - 3, 1.2,
             '"  核心金句引用  "',
             size=18, color=INK_SOFT, italic=True, font=FONT_SERIF,
             align=PP_ALIGN.CENTER)
    add_hline(s, 6.27, 5.6, 0.8, color=SAGE, pt=2)
    add_text(s, 0, 5.85, SLIDE_W_INCHES, 0.5,
             '感 谢 聆 听     ·     Thank You',
             size=20, color=SAGE_DEEP, font=FONT_SERIF, align=PP_ALIGN.CENTER)
```

---

## 通用建议

### 元素定位的思考方式

PPT 用绝对定位，所以你脑子里要有这套坐标：

```
slide width = 13.333"
slide height = 7.5"
左 padding = 0.7"
右 padding = 0.7"
内容宽度 = 11.93"

垂直分区:
0.55 - 1.85"  → 头部（eyebrow + 标题 + 副标题）
2.35 - 6.85"  → 主内容区（4.5" 高）
6.95 - 7.5"   → 底部脚注 / 引用
```

### 颜色搭配规则

- 主色：sage 系列（标题强调、按钮、第一组数据）
- 次色：coral 系列（对比、警示、第二组数据）
- 强调：gold 系列（最重要的数据点、价格、转化率）
- 中性：INK_SOFT (描述) → INK_MUTE (脚注) → INK (主标题)

### 字号规则

| 用途 | 字号 |
|---|---|
| 封面 hero | 72-76pt |
| Part divider 主标题 | 52pt |
| 内容页主标题 | 36-42pt |
| 卡片大标题 | 18-22pt |
| 副标题 | 15pt |
| 正文 | 12-13pt |
| 列表项 | 12-13pt |
| 表格内容 | 10-12pt |
| 表格表头 | 12-13pt |
| eyebrow / 装饰 Latin | 10-11pt |
| 脚注 | 10pt |

### 字体角色

- `FONT_SERIF` 中文宋体 → 所有标题 + 卡片大标题 + 引用
- `FONT_SANS` 中文黑体 → 所有正文 / 列表 / 描述
- `FONT_LATIN` Cormorant Garamond → 所有英文装饰（eyebrow、年份、label、"Q & A" 之类）

### 一张 slide 写超过 100 行代码？

回头看：
- 是不是没用 `header_block()` / `add_pretty_list()` / `build_table()` 这种 helper？
- 是不是在硬画 SVG？应该用 `render_svgs.py` 预渲染。
- 是不是为了对齐手动算了几十个坐标？接受 ~85% 还原度，不要纠结 1px 偏移。
