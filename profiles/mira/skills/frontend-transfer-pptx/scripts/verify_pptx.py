"""
验证生成的 PPTX 是否完整。

用法:
    python3 verify_pptx.py PPTX_FILE [--expect-slides N] [--html INDEX_HTML]

检查项:
1. 文件能被 python-pptx 重新打开（结构未损坏）
2. slide 数量
3. 每张 slide 的 shape 数（应 ≥ 1，识别空白页）
4. 提取每张 slide 的所有文字 → 检测是否有"明显未填充"的占位符
5. 如果给了 --html，对比 HTML 的 .slide 数量是否一致

退出码:
- 0: 通过
- 1: 失败
"""
import os
import re
import sys
import argparse
from pptx import Presentation


def extract_slide_text(slide):
    """提取 slide 上所有文字，返回连接字符串。"""
    parts = []
    for shape in slide.shapes:
        if shape.has_text_frame:
            for p in shape.text_frame.paragraphs:
                for r in p.runs:
                    if r.text:
                        parts.append(r.text)
        if shape.has_table:
            for row in shape.table.rows:
                for cell in row.cells:
                    for p in cell.text_frame.paragraphs:
                        for r in p.runs:
                            if r.text:
                                parts.append(r.text)
    return ' '.join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pptx', help='PPTX 文件路径')
    ap.add_argument('--expect-slides', type=int, default=None,
                    help='期望的 slide 数量（不指定则跳过此检查）')
    ap.add_argument('--html', default=None,
                    help='源 HTML 文件路径，用于对比 .slide 数量')
    ap.add_argument('--min-shapes', type=int, default=1,
                    help='每张 slide 最少 shape 数（默认 1）')
    args = ap.parse_args()

    if not os.path.exists(args.pptx):
        print(f'❌ 文件不存在: {args.pptx}')
        sys.exit(1)

    failures = []

    # 1. 能否打开
    try:
        prs = Presentation(args.pptx)
    except Exception as e:
        print(f'❌ 无法打开 PPTX: {e}')
        sys.exit(1)

    actual_slides = len(prs.slides)
    print(f'✓ PPTX 可正常打开 · 共 {actual_slides} 张 slide')

    # 2. slide 数量
    if args.expect_slides is not None:
        if actual_slides == args.expect_slides:
            print(f'✓ slide 数量 = {actual_slides}（符合预期）')
        else:
            failures.append(f'slide 数量不符: 预期 {args.expect_slides}, 实际 {actual_slides}')

    # 3. HTML 对比
    if args.html and os.path.exists(args.html):
        with open(args.html, encoding='utf-8') as f:
            html = f.read()
        html_slides = len(re.findall(r'<section class="slide', html))
        if html_slides == actual_slides:
            print(f'✓ HTML / PPTX slide 数量一致（{html_slides}）')
        else:
            failures.append(f'HTML 有 {html_slides} 张, PPTX 有 {actual_slides} 张')

    # 4. 每张 slide 的 shape 数 + 文字密度
    empty_slides = []
    text_density = []
    for i, slide in enumerate(prs.slides, start=1):
        n_shapes = len(slide.shapes)
        text = extract_slide_text(slide)
        n_chars = len(text)
        text_density.append((i, n_shapes, n_chars))
        if n_shapes < args.min_shapes:
            empty_slides.append(i)

    if empty_slides:
        failures.append(f'空白 slide: {empty_slides}')
    else:
        print(f'✓ 所有 slide 都有 ≥ {args.min_shapes} 个 shape')

    # 5. 文字密度报告
    total_shapes = sum(d[1] for d in text_density)
    total_chars = sum(d[2] for d in text_density)
    avg_shapes = total_shapes / actual_slides
    avg_chars = total_chars / actual_slides
    print(f'✓ 平均每张 slide：{avg_shapes:.1f} 个 shape · {avg_chars:.0f} 字符')

    # 6. 检测可疑的占位符
    placeholders = ['TODO', 'PLACEHOLDER', 'FIXME', 'XXX', '待填']
    suspicious = []
    for i, slide in enumerate(prs.slides, start=1):
        text = extract_slide_text(slide)
        for ph in placeholders:
            if ph in text:
                suspicious.append((i, ph))
    if suspicious:
        failures.append(f'发现疑似占位符: {suspicious}')
    else:
        print(f'✓ 未发现 TODO / PLACEHOLDER 等占位符')

    # 总结
    print()
    if failures:
        print('❌ 验证失败:')
        for f in failures:
            print(f'   - {f}')
        sys.exit(1)
    else:
        print('✅ 全部检查通过')
        sys.exit(0)


if __name__ == '__main__':
    main()
