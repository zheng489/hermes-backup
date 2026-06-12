# Chinese Academic Content · Swiss Style Layout Tips

Real-world fixes from a "纳米材料与人类生活" 8-page deck using Swiss Style (IKB theme). These are common pitfalls when mapping Chinese academic/tech content to the Swiss International Style templates.

## Layout Mapping for Chinese Academic/科普 Content

For an 8-page academic presentation (cover + 6 body + closing), this mapping worked after iteration:

| Page | Content | Layout | Why |
|------|---------|--------|-----|
| 1 | Cover / Title | **P1 Cover** (IKB full + ASCII) | Standard Swiss cover |
| 2 | Introduction + Pain Points | **S03 Split Statement** | Left half = bold claim, right half = 3 numbered items |
| 3 | Key Concepts / Advantages (3 items) | **P10 Dot Matrix** (dark bg) | Visual breather between intro and detail; 3 ink cards feel authoritative |
| 4 | 4 Categories / Materials | **S19 Four Cards** | 4 equal-weight items; can include small images in each card |
| 5 | Application 1 (text + image) | **Swiss Image Split** (5:7 cols) | Left explanatory text + right evidence image |
| 6 | Application 2 (text + image) | **Swiss Image Split** (5:7 cols) | Same pattern; can swap to 3-step process diagram in left column |
| 7 | Application 3 (text + image) | **Swiss Image Split** (5.5:6.5 cols, image left) | Varied layout; use `r-4x3` for denser images |
| 8 | Summary + Thanks | **P9 Closing Manifesto** | Left IKB + ASCII / right 3 takeaway items |

**Layout variety rule**: 8-page deck must use ≥6 distinct layouts. This mapping uses 7 (P1, S03, P10, S19, Swiss Image Split ×3, P9).

## Common Pitfalls & Fixes

### 1. Right-side list items bunched at top (S03 Split)
**Problem**: Three numbered items in the right half all crowd at the top, leaving bottom empty.
**Fix**: Change right half from `justify-content:center` + `margin-top` to `display:flex;flex-direction:column` with inner `flex:1;display:flex;flex-direction:column;justify-content:space-evenly`. Chrome gets `flex:0 0 auto`, foot gets `flex:0 0 auto`, the three items fill remaining space evenly.

### 2. Card descriptions too thin (P10 dark cards)
**Problem**: Chinese academic content needs more explanation than English tech copy. One-line descriptions feel insufficient.
**Fix**: Expand to 3-4 lines per card. Use concrete analogies (e.g. "1克碳纳米管的比表面积可达数百平方米，相当于一个标准网球场的面积"). Number labels use `var(--accent-bright)` instead of `var(--paper)` for subtle contrast on dark bg.

### 3. Images too small in card layout (S19 Four Cards)
**Problem**: `height:10vh` makes images tiny; `object-fit:contain` with fixed `width:100%;height:100%` doesn't center well.
**Fix**: 
- Image container: `height:16vh` (60% larger)
- Image itself: `max-width:100%;max-height:100%;object-fit:contain` (centers properly)
- Container: `display:flex;align-items:center;justify-content:center`
- Reduce card padding from `2.4vh 1.4vw` to `1.8vh 1.2vw` to reclaim space
- Text below image: expand from 1 line to 3-4 lines with specific details

### 4. Text-image split feels cramped (Swiss Image Split)
**Problem**: Left text column feels pushed down, image doesn't fill its area, caption floats.
**Fix**:
- Reduce title-to-content gap: `gap:2vh` instead of `4vh`
- Left column: `justify-content:flex-start;padding-top:.6vh`
- Image frame: `flex:1;min-height:0;max-height:44vh` (fills available height)
- Caption: `margin-top:0;padding-top:var(--sp-4)` (stays attached to image bottom)
- Bullet items: use flex row with `align-items:baseline` instead of `<div>` padding-left
- Key mechanisms in a `border-top` box at bottom, not floating in middle

### 5. P22 Image Hero background issues
**Problem**: Full-bleed hero image as slide background doesn't work well with available images (wrong aspect ratio, poor contrast, title block overlapping poorly).
**Fix**: **Don't force P22**. Replace with Swiss Image Split (left text + right image). Same image gets a proper frame, text gets clean white background, no overlapping issues. The 3-step process (光照激发 → ·OH → 降解) fits nicely as a 3-column KPI row in the left text column.

### 6. Image: text proportion imbalance (reverse split)
**Problem**: `swiss-img-split reverse` with default 7:5 gives image too much space, text too compressed.
**Fix**: Custom grid `grid-template-columns:5.5fr 6.5fr`. Use `r-4x3` (more square) instead of `r-16x10` for denser images. Set `max-height:38vh` to prevent the image from dominating the page. Keep image on left, text on right.

## Chinese Text Size Guidelines (Empirical)

These worked for a 1920×1080 display:

| Element | Size | Weight |
|---------|------|--------|
| Cover title (≤12 chars) | `min(11.6vw,19vh)` | 200 |
| Section title (≤10 chars) | `min(5vw,9vh)` | 200 |
| Page subtitle (t-cat) | `max(13px,.78vw)` | 600 (SemiBold) |
| Lead paragraph | `max(14px,1.05vw)` | 300 |
| Bullet body text | `max(14px,.82vw)` | 400 |
| Meta / footnote | `max(12px,.7vw)` | 500 |
| Accent number (01/02/03) | `min(3.8vw,7vh)` | 200 |
| 3-step process title | `min(2.2vw,4vh)` | 200 |

## Image Aspect Ratios for Academic Content

| Image Type | Ratio | When |
|------------|-------|------|
| Process / mechanism diagram | `r-16x10` with `fit-contain` | Most academic diagrams |
| Microscopy / TEM / SEM images | `r-4x3` | Dense visual detail needs more height |
| Data chart / infographic | `r-16x10` with `fit-contain` | Preserve label readability |
| Product / scene photo | `r-16x10` with `cover` | Full-bleed hero treatment |

## Icons

For Chinese academic decks, use these lucide icons:
- Water/droplet: `droplets`, `droplet`
- Nano/structure: `hexagon`, `atom`, `layers`
- Treatment/clean: `sparkles`, `filter`, `shield`
- Process: `arrow-right`, `zap`, `flame`
- Data: `bar-chart-3`, `trending-up`, `target`
