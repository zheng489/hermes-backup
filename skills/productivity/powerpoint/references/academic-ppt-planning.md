# Academic PPT Planning Template

A structured pre-creation planning workflow for academic presentations (课程汇报、期末展示、学术演讲).

## Workflow

1. **Read source materials** — extract the outline from .docx/pptx/text files
2. **Map content to page structure** — decide which page type each section maps to
3. **Assign images** — match existing illustrations to layout slots
4. **Produce the page-by-page plan** — output in the format below

## Standard 8-Page Structure

Academic PPTs follow a predictable narrative arc. This 8-page structure is a proven default:

| Page | Type | Layout | Image? | Purpose |
|------|------|--------|--------|---------|
| 1 | **封面** | 居中排版，深色背景渐变 | ❌ 无 | Title, subtitle, presenter, date |
| 2 | **引言/痛点** | 左字右图 (60/40) | ✅ 右图 | Problem statement, background |
| 3 | **过渡页** | 居中大字，深色背景 | ❌ 无 | Transition / "big idea" statement |
| 4 | **分类/材料** | 2×2 网格卡片 | ✅ 每卡一图 | Multi-category comparison |
| 5 | **应用一** | 左字右图 (60/40) | ✅ 右图 | First application area |
| 6 | **应用二** | 左字右图 (60/40) | ✅ 右图 | Second application area |
| 7 | **应用三** | 左字右图 (60/40) | ✅ 右图 | Third application area |
| 8 | **总结/致谢** | 浅色背景，左要点右感谢 | ❌ 无 | Key takeaways + acknowledgment |

## Color Palette: 科技蓝 + 石墨灰 + 洁净白

| Usage | Hex | Notes |
|-------|-----|-------|
| Cover/transition background | `#1A237E` → `#0D47A1` | Dark blue gradient |
| Content page background | `#FFFFFF` | Clean white |
| Title text | `#1A237E` | Deep blue |
| Body text | `#36454F` | Graphite gray |
| Emphasis / keywords | `#1565C0` | Tech blue |
| Card background | `#F5F8FC` | Light blue-gray |
| Card border | `#E3EDF5` | Light blue border |

## Typography for Chinese Academic PPTs

| Element | Font | Size |
|---------|------|------|
| Slide title | 微软雅黑 Bold | 36-44pt |
| Section header | 微软雅黑 Bold | 20-24pt |
| Body text | 微软雅黑 | 14-16pt |
| Captions | 微软雅黑 | 10-12pt |
| English/technical terms | Consolas | same as surrounding |

## Per-Page Layout Specs

### Page 1: 封面
- Deep gradient background, centered layout
- Title: 44pt white bold
- Subtitle: 20pt lighter shade
- Bottom strip: presenter info, course name, date
- Background texture: subtle water droplets / lattice / hex grid

### Pages 2, 5, 6, 7: 左字右图
- Left (60%): core content, structured as **bold keyword** + explanation
  - Start with a **核心金句** (one-line thesis statement) in larger/colored text
  - Follow with 3-5 bullet-like points using **bold labels**
- Right (40%): image slot
  - Mark as `【右侧插入图片：第X页插图.png】`
  - Include a one-line caption for the image

### Page 3: 过渡页
- Dark background, centered text
- One bold big-idea statement (e.g., "纳米尺度，带来全新可能")
- Subtitle with 2-3 keyword tags separated by dots
- Subtle background pattern (faded hexagonal grid or lattice lines)
- No image

### Page 4: 2×2 网格/卡片
- Four equal cards in a 2×2 grid
- Each card: image (top or left) + title + 2-3 bullet points
- Mark each image as `【配图：第四页插图N.png】` with caption
- Cards should have light background (`#F5F8FC`), subtle border, consistent spacing

### Page 8: 结束页
- Light background
- Left: summary points (3-4 key takeaways)
- Right: "感谢聆听" / "Q&A" in larger text
- Or: full-width centered "感谢聆听" with supporting tagline
- No image

## Image File Naming Convention

When preparing images for a PPT project, name them by target page:

```
第二页插图.png    →  Page 2 right-side image
第四页插图1.png   →  Page 4, card 1
第四页插图2.png   →  Page 4, card 2
第四页插图3.png   →  Page 4, card 3
第四页插图4.png   →  Page 4, card 4
第五页插图.png    →  Page 5 right-side image
第六页插图.png    →  Page 6 right-side image
第七页插图.png    →  Page 7 right-side image
```

## Output Format for the Plan

When delivering a page-by-page plan, use this exact format:

```
### 【第 X 页：页面标题】
- **版面布局设计**：左字右图 / 2×2网格 / 纯文字居中
- **左侧/主要内容**：
  * 核心金句：...
  * **加粗关键词** 后续解释...
  * **加粗关键词** 后续解释...
- **插图指引**：`【插入：第X页插图.png】`
  - *图片说明：一句话描述该图片的内容和作用。*
```

## When to Use This Template

Use this 8-page structure when:
- The user says "帮我规划一份PPT" or mentions a course presentation
- The content has 3-4 main application/category sections (each gets its own page)
- The target audience is an academic class (期末汇报, 课程展示)
- The user provides a docx outline but no layout specification

Adapt the page count up or down by adjusting the application section count — the cover/transition/grid/end skeleton stays the same.
