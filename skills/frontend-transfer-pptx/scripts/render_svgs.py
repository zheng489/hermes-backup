"""
从 frontend-slides HTML 提取所有 <svg> 元素，用 Chrome headless 渲染成高分辨率 PNG。

用法:
    python3 render_svgs.py [HTML_FILE] [OUT_DIR]

示例:
    python3 render_svgs.py index.html export_svg/

输出:
    export_svg/svg_01.png, svg_02.png, ...

注意：
- 自动检测 Chrome 路径（macOS / Windows / Linux）
- 给 Chrome --virtual-time-budget=12000 等 Google Fonts 加载
- 输出宽度固定 1920px，高度按 viewBox 比例自动算
"""
import os
import re
import sys
import shutil
import platform
import subprocess
import tempfile

# ----------------- 平台相关 -----------------
def detect_chrome():
    """检测当前系统的 Chrome / Chromium 路径。"""
    candidates = []
    sys_name = platform.system()
    if sys_name == 'Darwin':
        candidates += [
            '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
            '/Applications/Chromium.app/Contents/MacOS/Chromium',
            '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
        ]
    elif sys_name == 'Windows':
        candidates += [
            r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
            r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
        ]
    else:  # Linux
        for name in ('google-chrome', 'chromium', 'chromium-browser'):
            path = shutil.which(name)
            if path:
                return path
    for c in candidates:
        if os.path.exists(c):
            return c
    return None


def main():
    html_file = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
    out_dir   = sys.argv[2] if len(sys.argv) > 2 else 'export_svg'

    if not os.path.exists(html_file):
        print(f'❌ HTML 文件不存在: {html_file}')
        sys.exit(1)

    chrome = detect_chrome()
    if not chrome:
        print('❌ 找不到 Chrome / Chromium。请安装 Google Chrome 或 Microsoft Edge。')
        sys.exit(1)

    os.makedirs(out_dir, exist_ok=True)
    with open(html_file, encoding='utf-8') as f:
        html = f.read()

    # 提取所有 <svg ... viewBox=...>...</svg>
    svgs = re.findall(r'(<svg[^>]*viewBox[^>]*>.*?</svg>)', html, re.DOTALL)
    if not svgs:
        print('ℹ️  HTML 中未找到 SVG，跳过。')
        return
    print(f'找到 {len(svgs)} 个 SVG')

    for i, svg in enumerate(svgs):
        out = os.path.join(out_dir, f'svg_{i+1:02d}.png')

        # 解析 viewBox 算长宽比
        m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
        if not m:
            print(f'  跳过 #{i+1}: 无法解析 viewBox')
            continue
        vw, vh = float(m.group(1)), float(m.group(2))
        ratio = vw / vh

        # 输出宽度固定 1920，高度按比例 + 上下 padding
        target_w = 1920
        target_h = int(target_w / ratio) + 80

        # 包装为完整 HTML 页（含温暖治愈背景 + Google Fonts）
        page = f'''<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=Noto+Sans+SC:wght@300;400;500;700&family=Noto+Serif+SC:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
    width: 100%; height: 100%;
    background: #FDF9F1;
    font-family: "Noto Sans SC", "PingFang SC", sans-serif;
    -webkit-font-smoothing: antialiased;
}}
body {{
    display: flex; align-items: center; justify-content: center;
    padding: 30px;
}}
svg {{ width: 100%; max-width: 1860px; height: auto; display: block; }}
</style></head><body>
{svg}
</body></html>
'''
        with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as f:
            f.write(page)
            tmp_html = f.name

        cmd = [
            chrome, '--headless=new', '--disable-gpu', '--no-sandbox',
            '--hide-scrollbars',
            '--virtual-time-budget=12000',
            '--run-all-compositor-stages-before-draw',
            f'--window-size={target_w},{target_h}',
            f'--screenshot={out}',
            f'file://{tmp_html}',
        ]
        result = subprocess.run(cmd, capture_output=True)
        try:
            os.unlink(tmp_html)
        except OSError:
            pass

        if os.path.exists(out):
            kb = os.path.getsize(out) / 1024
            print(f'  ✓ {out} ({kb:.0f} KB, {target_w}×{target_h})')
        else:
            print(f'  ✗ {out} 失败')
            if result.stderr:
                print(result.stderr.decode('utf-8', errors='replace')[:500])


if __name__ == '__main__':
    main()
