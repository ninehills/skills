#!/usr/bin/env python3
import argparse
import html
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

SUPPORTED_EXTS = frozenset({".png", ".jpg", ".jpeg", ".pdf"})


@dataclass(frozen=True)
class ColorProfile:
    rel_path: str
    dominant_hue_deg: float
    saturation_mean: float
    value_mean: float
    hue_hist: np.ndarray
    mean_similarity: float = 1.0


def load_rgb_image(path: Path, pdf_dpi: int) -> Image.Image:
    if path.suffix.lower() != ".pdf":
        with Image.open(path) as raw_img:
            rgba = raw_img.convert("RGBA")
        white_bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        return Image.alpha_composite(white_bg, rgba).convert("RGB")
    try:
        import fitz
    except ImportError as exc:
        raise RuntimeError("读取 PDF 插图需安装 PyMuPDF: pip install PyMuPDF") from exc
    doc = fitz.open(path)
    try:
        scale = pdf_dpi / 72.0
        pix = doc[0].get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
        return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    finally:
        doc.close()


def rgb_array_to_hsv(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    max_c = rgb.max(axis=-1)
    min_c = rgb.min(axis=-1)
    delta = max_c - min_c

    hue = np.zeros_like(max_c)
    nonzero = delta > 1e-6
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]

    r_mask = nonzero & (max_c == r)
    g_mask = nonzero & (max_c == g)
    b_mask = nonzero & (max_c == b)

    hue[r_mask] = ((g[r_mask] - b[r_mask]) / delta[r_mask]) % 6.0
    hue[g_mask] = ((b[g_mask] - r[g_mask]) / delta[g_mask]) + 2.0
    hue[b_mask] = ((r[b_mask] - g[b_mask]) / delta[b_mask]) + 4.0
    hue = hue / 6.0

    sat = np.where(max_c > 1e-6, delta / np.maximum(max_c, 1e-6), 0.0)
    return hue, sat, max_c


def compute_profile(rel_path: str, img: Image.Image, sample_size: int, bins: int) -> ColorProfile:
    resized = img.resize((sample_size, sample_size))
    rgb = np.asarray(resized, dtype=np.float32) / 255.0
    hue, sat, val = rgb_array_to_hsv(rgb)

    chromatic = sat > 0.08
    if np.any(chromatic):
        dominant_hue = float(np.median(hue[chromatic])) * 360.0
        hist, _ = np.histogram(hue[chromatic], bins=bins, range=(0.0, 1.0))
    else:
        dominant_hue = 0.0
        hist = np.zeros(bins, dtype=np.float64)

    hist_norm = float(np.linalg.norm(hist))
    unit_hist = hist / hist_norm if hist_norm > 0 else hist.astype(np.float64)
    return ColorProfile(
        rel_path=rel_path,
        dominant_hue_deg=dominant_hue,
        saturation_mean=float(sat.mean()),
        value_mean=float(val.mean()),
        hue_hist=unit_hist,
    )


def pairwise_similarity(a: ColorProfile, b: ColorProfile) -> float:
    a_achromatic = float(np.linalg.norm(a.hue_hist)) == 0.0
    b_achromatic = float(np.linalg.norm(b.hue_hist)) == 0.0
    if a_achromatic and b_achromatic:
        hue_sim = 1.0
    elif a_achromatic or b_achromatic:
        hue_sim = 0.4
    else:
        hue_sim = float(np.dot(a.hue_hist, b.hue_hist))
    sat_sim = 1.0 - abs(a.saturation_mean - b.saturation_mean)
    val_sim = 1.0 - abs(a.value_mean - b.value_mean)
    return 0.6 * hue_sim + 0.25 * sat_sim + 0.15 * val_sim


def attach_mean_similarities(profiles: list[ColorProfile]) -> list[ColorProfile]:
    count = len(profiles)
    if count <= 1:
        return profiles
    enriched: list[ColorProfile] = []
    for idx, item in enumerate(profiles):
        scores = [pairwise_similarity(item, other) for j, other in enumerate(profiles) if j != idx]
        enriched.append(
            ColorProfile(
                rel_path=item.rel_path,
                dominant_hue_deg=item.dominant_hue_deg,
                saturation_mean=item.saturation_mean,
                value_mean=item.value_mean,
                hue_hist=item.hue_hist,
                mean_similarity=float(np.mean(scores)),
            )
        )
    return enriched


def render_html_report(profiles: list[ColorProfile], threshold: float) -> str:
    rows: list[str] = []
    for item in sorted(profiles, key=lambda p: p.mean_similarity):
        flagged = item.mean_similarity < threshold
        status = "偏离主风格" if flagged else "一致"
        row_style = " style='background:#fff3f3;'" if flagged else ""
        rows.append(
            f"<tr{row_style}>"
            f"<td><code>{html.escape(item.rel_path)}</code></td>"
            f"<td>{item.dominant_hue_deg:.1f}&deg;</td>"
            f"<td>{item.saturation_mean:.3f}</td>"
            f"<td>{item.value_mean:.3f}</td>"
            f"<td>{item.mean_similarity:.3f}</td>"
            f"<td>{status}</td>"
            "</tr>"
        )
    body_rows = "\n".join(rows)
    return (
        "<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'>"
        "<title>论文插图配色一致性报告</title>"
        "<style>body{font-family:system-ui,sans-serif;margin:2rem;}table{border-collapse:collapse;width:100%;}"
        "th,td{border:1px solid #d0d7de;padding:8px 12px;text-align:left;}th{background:#f6f8fa;}</style>"
        f"</head><body><h1>论文插图配色一致性报告</h1><p>一致性阈值：{threshold:.2f}（共 {len(profiles)} 幅插图）</p>"
        "<table><thead><tr><th>文件</th><th>主色相</th><th>平均饱和度</th><th>平均明度</th><th>均值相似度</th><th>状态</th></tr></thead>"
        f"<tbody>{body_rows}</tbody></table></body></html>\n"
    )


def collect_figure_files(input_dir: Path, recursive: bool) -> list[Path]:
    iterator = input_dir.rglob("*") if recursive else input_dir.glob("*")
    return sorted(
        p for p in iterator
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS and "cache" not in p.parts
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="检查论文插图色调与饱和度分布一致性")
    parser.add_argument("--input", required=True, help="插图目录路径")
    parser.add_argument("--output", default="color-audit.html", help="输出的 HTML 报告路径")
    parser.add_argument("--threshold", type=float, default=0.65, help="均值相似度告警阈值（0~1）")
    parser.add_argument("--recursive", action="store_true", help="递归扫描子目录")
    return parser


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    input_dir = Path(args.input).resolve()
    if not input_dir.is_dir():
        print(f"[ERROR] 插图目录不存在: {input_dir}", file=sys.stderr)
        return 2

    files = collect_figure_files(input_dir, args.recursive)
    if not files:
        print(f"[SKIP] 目录中未找到 PNG/JPG/PDF 插图: {input_dir}")
        return 0

    raw_profiles: list[ColorProfile] = []
    for fig_path in files:
        rel_name = str(fig_path.relative_to(input_dir))
        img = load_rgb_image(fig_path, pdf_dpi=150)
        raw_profiles.append(compute_profile(rel_name, img, sample_size=200, bins=36))

    profiles = attach_mean_similarities(raw_profiles)
    output_path = Path(args.output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_html_report(profiles, args.threshold), encoding="utf-8")

    outliers = [p for p in profiles if p.mean_similarity < args.threshold]
    print(f"已分析 {len(profiles)} 幅插图，偏离阈值（<{args.threshold:.2f}）共 {len(outliers)} 幅。报告：{output_path}")
    for item in outliers:
        print(f"  [WARN] {item.rel_path}: mean_similarity={item.mean_similarity:.3f}, hue={item.dominant_hue_deg:.1f}deg")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
