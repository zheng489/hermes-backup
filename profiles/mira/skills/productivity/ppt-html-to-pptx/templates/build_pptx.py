"""
PPTX 导出模板 - 将 guizang-ppt 瑞士风 HTML 内容转成可编辑 PPTX

使用方式：
  1. 修改 IMG_DIR 为你的 images/ 路径
  2. 修改每页的文字内容
  3. python build_pptx.py

依赖：pip install python-pptx
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

prs = Presentation()
prs.slide_width = Inches(13.333)  # 16:9
prs.slide_height = Inches(7.5)

# === 配色（IKB 克莱因蓝 - 瑞士风默认） ===
IKB = RGBColor(0, 47, 167)
IKB_LIGHT = RGBColor(91, 123, 255)
INK = RGBColor(10, 10, 10)
PAPER = RGBColor(250, 250, 248)
GRAY1 = RGBColor(240, 240, 238)
GRAY2 = RGBColor(212, 212, 210)
GRAY3 = RGBColor(115, 115, 115)
WHITE = RGBColor(255, 255, 255)
TEXT_SEC = RGBColor(82, 82, 82)

IMG_DIR = "C:\\Users\\郑\\Desktop\\nano-ppt-html\\images"  # ← 改为你的路径

# === 辅助函数 ===
def add_bg(slide, color):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color

def add_rect(slide, left, top, width, height, fill_color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    return shape

def add_text(slide, left, top, width, height, text, size=18, color=INK,
             bold=False, align=PP_ALIGN.LEFT, font='Microsoft YaHei'):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font
    p.alignment = align
    return box

def add_divider(slide, left, top, width, color=IKB, thick=2):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, Emu(thick * 12700))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()

def add_chrome(slide, left_txt, right_txt, page_num):
    add_text(slide, Inches(0.6), Inches(0.25), Inches(5), Inches(0.35),
             left_txt, 11, GRAY3, font='Consolas')
    add_text(slide, Inches(8.5), Inches(0.25), Inches(4.5), Inches(0.35),
             f"{right_txt} · {page_num} / 08", 11, GRAY3, align=PP_ALIGN.RIGHT, font='Consolas')

def add_img(slide, path, left, top, width, height):
    if os.path.exists(path):
        slide.shapes.add_picture(path, left, top, width, height)

# ================================================================
# 按需在此插入 8 页内容，参考下面示例结构
# ================================================================

# === Slide 1: 封面 ===
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, IKB)
add_text(slide, Inches(1), Inches(1.8), Inches(10), Inches(1.8),
         "标题", 56, WHITE)
add_text(slide, Inches(1), Inches(3.5), Inches(10), Inches(0.7),
         "副标题", 24, RGBColor(187, 222, 251))

# === 后续 7 页在此继续 ===

# ================================================================
prs.save("C:\\Users\\郑\\Desktop\\导出.pptx")
print(f"✅ 已生成，共 {len(prs.slides)} 页")
