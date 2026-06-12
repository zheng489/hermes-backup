"""
frontend-transfer-pptx · Builder Template
==========================================
Self-contained python-pptx 模板，把 frontend-slides HTML 重建为可编辑 PPTX。

使用方法：
1. 把这个文件复制到项目目录，重命名为 build_editable.py
2. 在底部 SLIDES = [] 列表里填入 builder 函数
3. 运行 python3 build_editable.py
4. 输出 [OUT_PPTX] 文件名

如何写 builder 函数：参考 references/slide_patterns.md
"""
import os
import platform
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# ============================================================
# 配置（按项目修改）
# ============================================================
OUT_PPTX = 'output-editable.pptx'
SLIDE_W_INCHES = 13.333   # 16:9 widescreen
SLIDE_H_INCHES = 7.5

# ============================================================
# 颜色常量（默认温暖治愈色板，复用 frontend-slides 默认主题）
# ============================================================
CREAM       = RGBColor(0xFB, 0xF6, 0xEC)  # 主背景
SAND        = RGBColor(0xF3, 0xE9, 0xD0)  # 次背景（divider 页）
PAPER       = RGBColor(0xFD, 0xF9, 0xF1)  # 卡片纸张色
PAPER_ALT   = RGBColor(0xF8, 0xF1, 0xDF)  # 表格交错色
INK         = RGBColor(0x3A, 0x28, 0x17)  # 主文字 · 墨咖
INK_SOFT    = RGBColor(0x6B, 0x58, 0x43)  # 次文字 · 暖棕
INK_MUTE    = RGBColor(0xA0, 0x91, 0x7C)  # 弱文字 · 灰棕
SAGE        = RGBColor(0x8C, 0xA9, 0x7C)  # 主色 · 鼠尾草绿
SAGE_DEEP   = RGBColor(0x5C, 0x7A, 0x4F)  # 深鼠尾草
SAGE_SOFT   = RGBColor(0xD4, 0xE0, 0xC6)  # 浅鼠尾草
CORAL       = RGBColor(0xD9, 0x7E, 0x6A)  # 次色 · 豆沙粉
CORAL_SOFT  = RGBColor(0xF3, 0xCF, 0xC3)  # 浅豆沙
GOLD        = RGBColor(0xC9, 0x95, 0x5A)  # 强调 · 暖金
GOLD_SOFT   = RGBColor(0xEF, 0xDE, 0xC0)  # 浅金
BORDER      = RGBColor(0xE5, 0xDC, 0xC8)  # 卡片边框
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)

# ============================================================
# 字体（自动检测平台并回退）
# ============================================================
_OS = platform.system()
if _OS == 'Darwin':  # macOS
    FONT_SERIF = 'Songti SC'
    FONT_SANS  = 'PingFang SC'
elif _OS == 'Windows':
    FONT_SERIF = 'SimSun'
    FONT_SANS  = 'Microsoft YaHei'
else:  # Linux 或其他
    FONT_SERIF = 'Noto Serif CJK SC'
    FONT_SANS  = 'Noto Sans CJK SC'

FONT_LATIN = 'Cormorant Garamond'  # 装饰拉丁字体（缺失时回退到 Times）

# ============================================================
# 布局常量
# ============================================================
PAD_L         = 0.7    # 左 padding
PAD_R         = 0.7    # 右 padding
PAD_T         = 0.55   # 顶 padding
CONTENT_X     = 0.7    # 内容左边界
CONTENT_W     = 11.93  # 内容可用宽度
HEAD_TITLE_Y  = 0.95   # 标题 y
HEAD_SUB_Y    = 1.75   # 副标题 y
MAIN_Y        = 2.35   # 主区起始 y
FOOTER_Y      = 6.95   # 页脚区 y

# ============================================================
# Presentation
# ============================================================
prs = Presentation()
prs.slide_width  = Inches(SLIDE_W_INCHES)
prs.slide_height = Inches(SLIDE_H_INCHES)
BLANK = prs.slide_layouts[6]  # 空白布局

# ============================================================
# Helpers · 基础元素
# ============================================================
def set_bg(slide, color=CREAM):
    """设置 slide 背景纯色填充。"""
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_text(slide, x, y, w, h, text, *, size=14, color=INK, bold=False,
             italic=False, font=FONT_SANS, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, line_spacing=1.2):
    """单段单 run 文本框。"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04); tf.margin_right = Inches(0.04)
    tf.margin_top  = Inches(0.02); tf.margin_bottom= Inches(0.02)
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    return tb

def add_runs(slide, x, y, w, h, runs_data, *, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, line_spacing=1.3):
    """单段多 run 文本框（用于混合粗体/颜色）。

    runs_data: list of dict, 每个 dict 含 text/size/color/bold/italic/font
    """
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04); tf.margin_right = Inches(0.04)
    tf.margin_top  = Inches(0.02); tf.margin_bottom= Inches(0.02)
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    for r in runs_data:
        run = p.add_run()
        run.text = r['text']
        run.font.name = r.get('font', FONT_SANS)
        run.font.size = Pt(r.get('size', 14))
        run.font.color.rgb = r.get('color', INK)
        run.font.bold = r.get('bold', False)
        run.font.italic = r.get('italic', False)
    return tb

def add_paragraphs(slide, x, y, w, h, paragraphs, *, align=PP_ALIGN.LEFT,
                   anchor=MSO_ANCHOR.TOP, line_spacing=1.3):
    """多段落文本框。每段是 list of run dicts。"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04); tf.margin_right = Inches(0.04)
    tf.margin_top  = Inches(0.02); tf.margin_bottom= Inches(0.02)
    tf.vertical_anchor = anchor
    for i, para in enumerate(paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        for r in para:
            run = p.add_run()
            run.text = r['text']
            run.font.name = r.get('font', FONT_SANS)
            run.font.size = Pt(r.get('size', 14))
            run.font.color.rgb = r.get('color', INK)
            run.font.bold = r.get('bold', False)
            run.font.italic = r.get('italic', False)
    return tb

def add_card(slide, x, y, w, h, *, fill=PAPER, border=BORDER, border_pt=0.75,
             top_accent=None, left_accent=None, accent_pt=3):
    """圆角卡片。可选顶部 / 左侧色条点缀。"""
    rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                   Inches(x), Inches(y), Inches(w), Inches(h))
    rect.adjustments[0] = 0.06  # 较小圆角
    rect.fill.solid()
    rect.fill.fore_color.rgb = fill
    rect.line.color.rgb = border
    rect.line.width = Pt(border_pt)
    rect.shadow.inherit = False
    if top_accent:
        accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                         Inches(x + 0.15), Inches(y + 0.05),
                                         Inches(w - 0.3), Pt(accent_pt))
        accent.fill.solid()
        accent.fill.fore_color.rgb = top_accent
        accent.line.fill.background()
    if left_accent:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                      Inches(x), Inches(y + 0.1),
                                      Pt(accent_pt), Inches(h - 0.2))
        bar.fill.solid()
        bar.fill.fore_color.rgb = left_accent
        bar.line.fill.background()
    return rect

def add_hline(slide, x, y, w, color=SAGE, pt=2):
    """水平细线。"""
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                   Inches(x), Inches(y), Inches(w), Pt(pt))
    line.fill.solid()
    line.fill.fore_color.rgb = color
    line.line.fill.background()
    return line

def add_image(slide, path, x, y, w=None, h=None):
    """嵌入图片。w 或 h 给一个就够，另一个会等比缩放。"""
    if not os.path.exists(path):
        print(f'  ⚠ 图片不存在: {path}')
        return None
    kwargs = {'left': Inches(x), 'top': Inches(y)}
    if w: kwargs['width'] = Inches(w)
    if h: kwargs['height'] = Inches(h)
    return slide.shapes.add_picture(path, **kwargs)

def add_marker(slide, x, y, label, *, color=SAGE_DEEP, bg=SAGE_SOFT, size=12,
               diam=0.32):
    """圆形小标记，常用于列表项左侧（A/1/✦ 等）。"""
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL,
                                     Inches(x), Inches(y),
                                     Inches(diam), Inches(diam))
    circle.fill.solid()
    circle.fill.fore_color.rgb = bg
    circle.line.fill.background()
    tf = circle.text_frame
    tf.margin_left = Inches(0); tf.margin_right = Inches(0)
    tf.margin_top  = Inches(0); tf.margin_bottom= Inches(0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = label
    run.font.name = FONT_LATIN
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = True
    return circle

# ============================================================
# Helpers · 复合组件
# ============================================================
def add_eyebrow(slide, x, y, text, color=SAGE_DEEP):
    """斜体小标签（章节标识，'chapter 1 · slide 2' 之类）。"""
    return add_text(slide, x, y, 12, 0.3, text,
                    size=11, color=color, italic=True, font=FONT_LATIN)

def add_title(slide, x, y, text, *, size=38, color=INK):
    """大标题。"""
    return add_text(slide, x, y, 12.5, 0.85, text,
                    size=size, color=color, bold=True, font=FONT_SERIF)

def add_subtitle(slide, x, y, text, *, size=15, color=INK_SOFT, w=12.5):
    """副标题。"""
    return add_text(slide, x, y, w, 0.5, text,
                    size=size, color=color, font=FONT_SANS)

def add_quote(slide, x, y, w, h, text, *, accent=SAGE, italic=True, size=15,
              align=PP_ALIGN.LEFT):
    """带左色条的引用块。"""
    add_card(slide, x, y, w, h, fill=PAPER, border=BORDER, border_pt=0.75,
             left_accent=accent, accent_pt=4)
    add_text(slide, x + 0.2, y + 0.18, w - 0.35, h - 0.35, text,
             size=size, color=INK, italic=italic, font=FONT_SERIF,
             align=align, anchor=MSO_ANCHOR.MIDDLE)

def header_block(slide, eyebrow_text, title_text, subtitle_text, *,
                 title_size=38):
    """标准内容页 head 区：eyebrow + 标题 + 副标题，按布局常量定位。"""
    add_eyebrow(slide, CONTENT_X, PAD_T, eyebrow_text)
    add_title(slide, CONTENT_X, HEAD_TITLE_Y, title_text, size=title_size)
    if subtitle_text:
        add_subtitle(slide, CONTENT_X, HEAD_SUB_Y, subtitle_text)

def build_table(slide, x, y, w, h, headers, rows, *, col_widths=None,
                header_bg=SAGE_SOFT, header_fg=SAGE_DEEP,
                body_size=11, header_size=12, bold_first=True):
    """构建原生 PPT Table。

    headers: list of str
    rows:    list of tuples
    col_widths: 可选，list of float (英寸)，长度需等于列数
    """
    n_rows = len(rows) + 1
    n_cols = len(headers)
    shape = slide.shapes.add_table(rows=n_rows, cols=n_cols,
                                    left=Inches(x), top=Inches(y),
                                    width=Inches(w), height=Inches(h))
    table = shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            table.columns[i].width = Inches(cw)

    def style_cell(cell, txt, *, is_header, c_idx, r_idx):
        cell.text = txt
        cell.margin_left   = Inches(0.13)
        cell.margin_right  = Inches(0.13)
        cell.margin_top    = Inches(0.06)
        cell.margin_bottom = Inches(0.06)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.fill.solid()
        if is_header:
            cell.fill.fore_color.rgb = header_bg
        else:
            cell.fill.fore_color.rgb = PAPER_ALT if (c_idx + r_idx) % 2 == 0 else PAPER
        for p in cell.text_frame.paragraphs:
            for run in p.runs:
                run.font.name = FONT_SERIF if is_header else FONT_SANS
                run.font.size = Pt(header_size if is_header else body_size)
                if is_header:
                    run.font.bold = True
                    run.font.color.rgb = header_fg
                else:
                    if bold_first and c_idx == 0:
                        run.font.bold = True
                        run.font.color.rgb = INK
                    else:
                        run.font.color.rgb = INK_SOFT

    for c, header in enumerate(headers):
        style_cell(table.cell(0, c), header, is_header=True, c_idx=c, r_idx=0)
    for r, row in enumerate(rows, start=1):
        for c, txt in enumerate(row):
            style_cell(table.cell(r, c), str(txt), is_header=False,
                       c_idx=c, r_idx=r)
    return table

def add_pretty_list(slide, x, y, w, items, *, marker_colors=None,
                    item_height=0.55, label_size=13, content_size=13):
    """带圆形 marker 的列表。

    items: list of (marker_label, label, content)
    marker_colors: list of (bg, fg)，按顺序循环
    """
    if not marker_colors:
        marker_colors = [(SAGE_SOFT, SAGE_DEEP), (CORAL_SOFT, CORAL),
                         (GOLD_SOFT, GOLD)]
    cur_y = y
    for i, (mk, label, content) in enumerate(items):
        bg, fg = marker_colors[i % len(marker_colors)]
        add_marker(slide, x, cur_y + 0.06, mk, color=fg, bg=bg, size=11)
        add_runs(slide, x + 0.45, cur_y, w - 0.45, item_height,
                 [
                     {'text': label, 'size': label_size, 'color': INK,
                      'bold': True, 'font': FONT_SANS},
                     {'text': '  ' + content, 'size': content_size,
                      'color': INK_SOFT, 'font': FONT_SANS},
                 ],
                 line_spacing=1.35)
        cur_y += item_height + 0.08

def build_part_divider(num_text, eyebrow_text, title_text, sub_text):
    """章节分隔页：左侧大数字 + 右侧标题 + 描述。"""
    slide = prs.slides.add_slide(BLANK)
    set_bg(slide, SAND)
    # 大数字
    add_text(slide, 0.6, 1.4, 5, 5, num_text,
             size=240, color=SAGE, italic=True,
             font=FONT_LATIN, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    # 副线
    add_text(slide, 5.6, 2.6, 7.0, 0.4, eyebrow_text,
             size=15, color=SAGE_DEEP, italic=True, font=FONT_LATIN)
    # 标题
    add_text(slide, 5.6, 3.05, 7.5, 1.0, title_text,
             size=52, color=INK, bold=True, font=FONT_SERIF)
    # 描述（可包含 \n）
    add_text(slide, 5.6, 4.25, 7.5, 1.5, sub_text,
             size=18, color=INK_SOFT, italic=True,
             font=FONT_SERIF, line_spacing=1.5)
    return slide

# ============================================================
# Slide builder 函数（在这里填入项目特定的 slide 函数）
# ============================================================

# def slide_01_cover():
#     s = prs.slides.add_slide(BLANK)
#     set_bg(s, CREAM)
#     # ...

# def slide_02_toc():
#     ...

# 参考 references/slide_patterns.md 了解每种 slide 类型的写法

# ============================================================
# 入口
# ============================================================
SLIDES = [
    # slide_01_cover,
    # slide_02_toc,
    # ...
]

if __name__ == '__main__':
    if not SLIDES:
        print('⚠ SLIDES 列表为空。请在脚本里填入 builder 函数后再运行。')
        print('   参考 references/slide_patterns.md')
        exit(1)
    for i, fn in enumerate(SLIDES, 1):
        print(f'  {i:02d}. {fn.__name__}')
        fn()
    prs.save(OUT_PPTX)
    size_mb = os.path.getsize(OUT_PPTX) / 1024 / 1024
    print(f'\n✅ {OUT_PPTX} · {size_mb:.1f} MB · {len(prs.slides)} 张')
