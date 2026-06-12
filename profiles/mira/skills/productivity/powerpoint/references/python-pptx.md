# python-pptx: Programmatic PPTX Generation (Chinese‑Language Focus)

Use this as an alternative to `pptxgenjs` (Node.js) when Node deps can't be installed, or when you need to recreate an HTML/CSS presentation (e.g. guizang‑ppt) as a real .pptx file.

## When to Use

- The user asks to "export HTML as PPTX" but browser automation (Puppeteer/Playwright) can't be installed
- The presentation has Chinese text that needs proper font handling (Microsoft YaHei / Consolas)
- You already have content organised and images ready — rebuilding in python‑pptx is then just mechanical layout work
- The target is a **real editable .pptx** (not a slide‑image‑based PPTX)

## Setup

```
uv pip install python-pptx
```

## Basic Structure

```python
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

prs = Presentation()
prs.slide_width = Inches(13.333)   # 16:9 widescreen
prs.slide_height = Inches(7.5)

slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank layout
```

## Common Helpers

### Background Color
```python
bg = slide.background
fill = bg.fill
fill.solid()
fill.fore_color.rgb = RGBColor(250, 250, 248)
```

### Solid Rectangle (splits, cards, bars)
```python
shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
shape.fill.solid()
shape.fill.fore_color.rgb = RGBColor(10, 10, 10)
shape.line.fill.background()   # remove 1pt default border
```

### Text Box with Chinese font
```python
txBox = slide.shapes.add_textbox(Inches(0.6), Inches(1.8), Inches(6), Inches(1))
tf = txBox.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "纳米材料与人类生活"
p.font.size = Pt(56)
p.font.color.rgb = RGBColor(255, 255, 255)
p.font.name = "Microsoft YaHei"
p.alignment = PP_ALIGN.LEFT
```

### Image
```python
if os.path.exists(img_path):
    slide.shapes.add_picture(img_path, Inches(7.5), Inches(1.5), Inches(5), Inches(4.5))
```

## IKB Swiss‑Style Color Palette

| Role        | RGB                        | Hex     | Notes                    |
|-------------|----------------------------|---------|--------------------------|
| Paper (bg)  | `RGBColor(250, 250, 248)`  | `FAFAF8`| Off‑white                |
| Ink (text)  | `RGBColor(10, 10, 10)`     | `0A0A0A`| Near‑black               |
| Accent IKB  | `RGBColor(0, 47, 167)`     | `002FA7`| Klein Blue               |
| Accent light| `RGBColor(91, 123, 255)`   | `5B7BFF`| On‑dark highlights       |
| Grey‑1      | `RGBColor(240, 240, 238)`  | `F0F0EE`| Card bg                  |
| Grey‑2      | `RGBColor(212, 212, 210)`  | `D4D4D2`| Dividers                 |
| Grey‑3      | `RGBColor(115, 115, 115)`  | `737373`| Meta/helper              |
| Text sec    | `RGBColor(82, 82, 82)`     | `525252`| Body text                |

## Font Mapping (CSS vw → fixed Pt)

| CSS value             | Pt()     | Use case              |
|-----------------------|----------|-----------------------|
| `min(11.6vw, 19vh)`  | `Pt(56)` | Cover hero title      |
| `min(7.2vw, 13vh)`   | `Pt(34)` | Section title         |
| `min(5vw, 9vh)`      | `Pt(24)` | 2‑line heading        |
| `max(18px,1.4vw)`    | `Pt(18)` | Card title / sub      |
| `max(14px,1.1vw)`    | `Pt(14)` | Body / lead           |
| `11px`               | `Pt(11)` | Chrome / meta         |
| `9px`                | `Pt(9)`  | Caption / footnote    |

## Pitfalls

### 1. RGBColor takes exactly 3 args (no alpha)
```python
# ❌ TypeError
RGBColor(255, 255, 255, 60)

# ✅ Approximate with a lighter shade
RGBColor(200, 200, 220)
```

### 2. Chinese smart quotes in Python strings
Same issue as pptxgenjs. Python gets confused when `"` (U+201C) appears inside a `"` delimited string.
```python
# ❌ SyntaxError
desc = "实现"1+1>2"的协同效应"

# ✅ Single‑quote outer string
desc = '实现"1+1>2"的协同效应'

# ✅ Or use Chinese brackets 「」
desc = "实现「1+1>2」的协同效应"
```

### 3. Always call `line.fill.background()` on color blocks
Every rectangle shape gets a 1pt dark outline by default. Remove it explicitly:
```python
shape.line.fill.background()
```

### 4. Use absolute image paths on Chinese‑username Windows
```python
img_path = os.path.join("C:\\Users\\郑\\Desktop\\project", "images", "slide05.png")
```

## Layout Approximation (guizang‑ppt → python‑pptx)

| CSS construct | python‑pptx approximation |
|---------------|---------------------------|
| `1fr 1fr` split | `Inches(0)`–`Inches(6.67)` left, `Inches(6.67)`–`Inches(13.33)` right |
| `padding: 5.6vh 5vw` | → `Inches(0.6)` left, `Inches(0.4)` top margin |
| 4‑card grid (S19) | Each card `Inches(2.85)` wide × `Inches(0.3)` gap |
| Bottom safe area | Leave `Inches(0.6)` from bottom |

## Verification
```bash
python -m markitdown output.pptx | head -40
```
