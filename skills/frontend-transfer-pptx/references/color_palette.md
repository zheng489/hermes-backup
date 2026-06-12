# Color Palette 参考

frontend-slides skill 的默认主题是「温暖治愈」(warm-healing)。`builder_template.py` 顶部已经定义了所有色板常量，可以直接使用。如果客户的 HTML 用了别的主题，可以在这里查到对应的 RGB 替换。

## 默认温暖治愈色板（Warm Healing）

| 常量名 | RGB | 说明 |
|---|---|---|
| `CREAM` | `#FBF6EC` | 主背景 · 温暖米色 |
| `SAND` | `#F3E9D0` | 次背景 · 淡沙色（divider 页用） |
| `PAPER` | `#FDF9F1` | 卡片纸张色（卡片填充） |
| `PAPER_ALT` | `#F8F1DF` | 表格交错色 |
| `INK` | `#3A2817` | 主文字 · 墨咖 |
| `INK_SOFT` | `#6B5843` | 次文字 · 暖棕 |
| `INK_MUTE` | `#A0917C` | 弱文字 · 灰棕 |
| `SAGE` | `#8CA97C` | 主色 · 鼠尾草绿 |
| `SAGE_DEEP` | `#5C7A4F` | 深鼠尾草 |
| `SAGE_SOFT` | `#D4E0C6` | 浅鼠尾草 |
| `CORAL` | `#D97E6A` | 次色 · 豆沙粉 |
| `CORAL_SOFT` | `#F3CFC3` | 浅豆沙 |
| `GOLD` | `#C9955A` | 强调 · 暖金 |
| `GOLD_SOFT` | `#EFDEC0` | 浅金 |
| `BORDER` | `#E5DCC8` | 卡片边框 |

## 从 HTML 反查色板

如果不确定 HTML 用的是哪个主题，去看 `index.html` 顶部的 `:root` CSS 变量：

```css
:root {
    --bg-cream: #FBF6EC;        /* → CREAM */
    --bg-sand: #F3E9D0;          /* → SAND */
    --bg-paper: #FDF9F1;         /* → PAPER */
    --ink: #3A2817;              /* → INK */
    /* ... */
}
```

直接对照 hex 值就能映射到 builder template 的常量名。

## 其他常见 frontend-slides 主题（参考）

如果客户用了非默认主题，下面这些是 frontend-slides 常见的几套色板。把 `builder_template.py` 顶部的 `RGBColor(...)` 值替换即可。

### 商务严谨（Business Navy）

```python
CREAM       = RGBColor(0xF7, 0xF8, 0xFA)  # 冷白
PAPER       = RGBColor(0xFF, 0xFF, 0xFF)  # 纯白
INK         = RGBColor(0x0F, 0x1B, 0x2E)  # 深海军蓝
INK_SOFT    = RGBColor(0x3D, 0x4B, 0x5C)
INK_MUTE    = RGBColor(0x8A, 0x96, 0xA8)
SAGE        = RGBColor(0x2C, 0x57, 0x9F)  # 主蓝
SAGE_DEEP   = RGBColor(0x16, 0x37, 0x6E)
SAGE_SOFT   = RGBColor(0xD8, 0xE2, 0xF1)
CORAL       = RGBColor(0xE0, 0x4F, 0x4F)  # 警示红
GOLD        = RGBColor(0xE8, 0xA8, 0x21)
BORDER      = RGBColor(0xDC, 0xE0, 0xE6)
```

### 科技锐利（Tech Dark）

```python
CREAM       = RGBColor(0x0E, 0x12, 0x1A)  # 黑蓝底
PAPER       = RGBColor(0x18, 0x1F, 0x2D)
INK         = RGBColor(0xFF, 0xFF, 0xFF)  # 主文字白色
INK_SOFT    = RGBColor(0xC0, 0xC8, 0xD4)
INK_MUTE    = RGBColor(0x6F, 0x7A, 0x8C)
SAGE        = RGBColor(0x00, 0xE5, 0xFF)  # 青绿主色
SAGE_DEEP   = RGBColor(0x00, 0xA8, 0xBA)
CORAL       = RGBColor(0xFF, 0x52, 0x9C)  # 霓虹粉
GOLD        = RGBColor(0xFF, 0xD9, 0x4A)
BORDER      = RGBColor(0x2A, 0x33, 0x46)
```

> ⚠️ 暗色主题在 PPT 里要特别注意：默认的 `slide.background` 在 PowerPoint 一些版本下会被打印 / 导出时被忽略。最稳的做法是给 slide 加一个跟 slide 同尺寸的纯色矩形作为最底层，保证背景色在所有 viewer 里都能正确显示。

### 编辑器严肃（Editorial Black）

```python
CREAM       = RGBColor(0xF5, 0xF1, 0xE8)  # 米黄
PAPER       = RGBColor(0xFB, 0xF8, 0xF1)
INK         = RGBColor(0x0E, 0x0E, 0x0E)  # 纯黑
INK_SOFT    = RGBColor(0x44, 0x44, 0x44)
INK_MUTE    = RGBColor(0x8F, 0x8F, 0x8F)
SAGE        = RGBColor(0x0E, 0x0E, 0x0E)  # 主色就用黑
CORAL       = RGBColor(0xC4, 0x36, 0x36)  # 单一红点缀
BORDER      = RGBColor(0xD0, 0xCC, 0xC0)
```

## 配色搭配规则（不论主题）

无论用哪套色板，都遵循同一个角色分配：

- **CREAM / PAPER**：背景 / 卡片填充
- **INK / INK_SOFT / INK_MUTE**：文字三级层次
- **SAGE 系列**：主色（标题强调、按钮、第一组数据）
- **CORAL 系列**：次色（对比、警示、第二组数据）
- **GOLD 系列**：强调（最重要的数据点、价格、转化率）
- **BORDER**：卡片 / 表格边框

这样写出来的 builder 函数，换主题时只改顶部 10 来行常量，整个 PPT 视觉就跟着变了。

## 常用透明度模拟

PPT 不像 CSS 那样有 `rgba(140, 169, 124, 0.4)`。如果需要"半透明的鼠尾草绿"，自己算一下混合色：

```python
def lerp(c1, c2, t):
    """线性混合两个颜色，t=0 是 c1，t=1 是 c2。"""
    r1, g1, b1 = c1[0], c1[1], c1[2]
    r2, g2, b2 = c2[0], c2[1], c2[2]
    return RGBColor(
        int(r1 + (r2 - r1) * t),
        int(g1 + (g2 - g1) * t),
        int(b1 + (b2 - b1) * t),
    )

# 举例：把 SAGE 和 CREAM 按 60% 混合（模拟 sage 上的 40% 不透明度）
SAGE_TRANSPARENT = lerp(SAGE, CREAM, 0.6)
```
