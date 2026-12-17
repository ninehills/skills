#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEFAULT_PRESETS="${SCRIPT_DIR}/../assets/command.tex"

INPUT_TEX=""
OUTPUT_PATH=""
EXPORT_PNG=0
DPI=300
PRESETS_FILE=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --output|-o)
            OUTPUT_PATH="$2"
            shift 2
            ;;
        --png)
            EXPORT_PNG=1
            shift
            ;;
        --dpi)
            DPI="$2"
            shift 2
            ;;
        --presets)
            PRESETS_FILE="$2"
            shift 2
            ;;
        -h|--help)
            echo "用法: $0 <input.tex> [--output <out.pdf|out.png>] [--png] [--dpi 300] [--presets <command.tex>]"
            exit 0
            ;;
        *)
            if [[ -z "$INPUT_TEX" ]]; then
                INPUT_TEX="$1"
                shift
            else
                echo "[ERROR] 未知参数: $1" >&2
                exit 1
            fi
            ;;
    esac
done

if [[ -z "$INPUT_TEX" || ! -f "$INPUT_TEX" ]]; then
    echo "[ERROR] 请提供有效的 TikZ .tex 输入文件" >&2
    exit 1
fi

ABS_INPUT="$(cd "$(dirname "$INPUT_TEX")" && pwd)/$(basename "$INPUT_TEX")"
INPUT_DIR="$(dirname "$ABS_INPUT")"
STEM="$(basename "$ABS_INPUT" .tex)"

if [[ -z "$PRESETS_FILE" ]]; then
    if [[ -f "${INPUT_DIR}/../../setup/command.tex" ]]; then
        PRESETS_FILE="$(cd "${INPUT_DIR}/../../setup" && pwd)/command.tex"
    elif [[ -f "${INPUT_DIR}/../../setup/tikz-presets.tex" ]]; then
        PRESETS_FILE="$(cd "${INPUT_DIR}/../../setup" && pwd)/tikz-presets.tex"
    elif [[ -f "$DEFAULT_PRESETS" ]]; then
        PRESETS_FILE="$DEFAULT_PRESETS"
    fi
fi

if [[ "$OUTPUT_PATH" == *.png ]]; then
    EXPORT_PNG=1
fi

if [[ -z "$OUTPUT_PATH" ]]; then
    if [[ "$EXPORT_PNG" -eq 1 ]]; then
        OUTPUT_PATH="${INPUT_DIR}/${STEM}.png"
    else
        OUTPUT_PATH="${INPUT_DIR}/${STEM}.pdf"
    fi
fi

mkdir -p "$(dirname "$OUTPUT_PATH")"
ABS_OUTPUT="$(cd "$(dirname "$OUTPUT_PATH")" && pwd)/$(basename "$OUTPUT_PATH")"

WORKDIR="$(mktemp -d)"
trap 'rm -rf "$WORKDIR"' EXIT

PRESET_INPUT_LINE=""
if [[ -n "$PRESETS_FILE" && -f "$PRESETS_FILE" ]]; then
    PRESET_INPUT_LINE="\\input{${PRESETS_FILE}}"
fi

cat > "${WORKDIR}/standalone_fig.tex" <<EOF
\\documentclass[tikz,border=6pt]{standalone}
\\usepackage[UTF8]{ctex}
\\usepackage{amsmath,amssymb,xcolor,xspace,listings}
\\usepackage{tikz}
\\usetikzlibrary{arrows.meta,positioning,shapes,shapes.geometric,calc,fit,backgrounds,matrix,chains,decorations.pathreplacing,decorations.markings,patterns}
\\usepackage{pgfplots}
\\pgfplotsset{compat=1.18}
\\usepgfplotslibrary{groupplots}
${PRESET_INPUT_LINE}
\\begin{document}
\\input{${ABS_INPUT}}
\\end{document}
EOF

if ! (cd "$WORKDIR" && xelatex -interaction=nonstopmode -halt-on-error standalone_fig.tex > /dev/null 2>&1); then
    echo "[ERROR] XeLaTeX 编译失败，末尾日志：" >&2
    tail -n 35 "${WORKDIR}/standalone_fig.log" >&2 || true
    exit 1
fi

if [[ "$EXPORT_PNG" -eq 0 ]]; then
    cp "${WORKDIR}/standalone_fig.pdf" "$ABS_OUTPUT"
    echo "[OK] 已生成矢量图: ${ABS_OUTPUT}"
    exit 0
fi

if command -v pdftoppm > /dev/null 2>&1; then
    pdftoppm -png -r "$DPI" -singlefile "${WORKDIR}/standalone_fig.pdf" "${WORKDIR}/out"
    cp "${WORKDIR}/out.png" "$ABS_OUTPUT"
elif command -v magick > /dev/null 2>&1; then
    magick -density "$DPI" "${WORKDIR}/standalone_fig.pdf" -quality 100 "$ABS_OUTPUT"
elif command -v convert > /dev/null 2>&1; then
    convert -density "$DPI" "${WORKDIR}/standalone_fig.pdf" -quality 100 "$ABS_OUTPUT"
elif command -v sips > /dev/null 2>&1; then
    sips -s format png "${WORKDIR}/standalone_fig.pdf" --out "$ABS_OUTPUT" > /dev/null
else
    echo "[ERROR] 未找到 PDF 转 PNG 工具（需 pdftoppm / ImageMagick / macOS sips）" >&2
    exit 1
fi

echo "[OK] 已生成位图预览: ${ABS_OUTPUT}"
