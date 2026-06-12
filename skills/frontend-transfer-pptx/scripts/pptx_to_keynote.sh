#!/usr/bin/env bash
#
# 把 PPTX 转成 Keynote (.key) 文件 — 仅 macOS。
#
# 用法:
#   bash pptx_to_keynote.sh INPUT.pptx OUTPUT.key
#
# 工作原理:
#   用 AppleScript 让 Keynote 在后台打开 PPTX，然后 save in 成 .key。
#   PPTX 里的所有原生 PPT 形状（文本框、圆角矩形、表格、图片）都会被
#   Keynote 完整识别并保留可编辑性。
#
set -euo pipefail

if [[ "$(uname -s)" != "Darwin" ]]; then
    echo "❌ 此脚本仅支持 macOS（依赖 Keynote 和 AppleScript）" >&2
    echo "   在 Windows / Linux 上：直接用 .pptx 文件，或在 Mac 上手动转换。" >&2
    exit 1
fi

if [[ $# -lt 2 ]]; then
    echo "用法: bash pptx_to_keynote.sh INPUT.pptx OUTPUT.key" >&2
    exit 1
fi

INPUT="$1"
OUTPUT="$2"

if [[ ! -f "$INPUT" ]]; then
    echo "❌ 输入文件不存在: $INPUT" >&2
    exit 1
fi

# 转成绝对路径（AppleScript 需要）
INPUT="$(cd "$(dirname "$INPUT")" && pwd)/$(basename "$INPUT")"
OUTPUT_DIR="$(cd "$(dirname "$OUTPUT")" && pwd)"
OUTPUT="$OUTPUT_DIR/$(basename "$OUTPUT")"

# 删掉旧的输出文件（Keynote 的 save 不会覆盖）
rm -rf "$OUTPUT"

# 检查 Keynote 是否安装
if [[ ! -d "/Applications/Keynote.app" ]]; then
    echo "❌ 未检测到 Keynote.app。请先在 Mac App Store 安装 Keynote。" >&2
    exit 1
fi

echo "→ Keynote 正在打开 $INPUT"
osascript <<EOF
tell application "Keynote"
    activate
    set theDoc to open POSIX file "$INPUT"
    delay 4
    save theDoc in POSIX file "$OUTPUT"
    delay 2
    close theDoc saving no
end tell
EOF

if [[ -e "$OUTPUT" ]]; then
    SIZE=$(du -sh "$OUTPUT" | cut -f1)
    echo "✅ 生成 $OUTPUT ($SIZE)"
else
    echo "❌ Keynote 转换失败" >&2
    exit 1
fi
