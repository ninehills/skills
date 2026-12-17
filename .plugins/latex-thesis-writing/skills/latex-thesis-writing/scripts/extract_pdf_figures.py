#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path


def extract_embedded_images(pdf_path: Path, output_dir: Path, min_dimension: int) -> list[Path]:
    try:
        import fitz
    except ImportError as exc:
        raise RuntimeError("需要安装 PyMuPDF: pip install PyMuPDF") from exc

    output_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    seen_xrefs: set[int] = set()

    doc = fitz.open(pdf_path)
    try:
        for page_index in range(len(doc)):
            for img_order, img_info in enumerate(doc[page_index].get_images(full=True), start=1):
                xref = img_info[0]
                if xref in seen_xrefs:
                    continue
                seen_xrefs.add(xref)

                extracted = doc.extract_image(xref)
                width = int(extracted["width"])
                height = int(extracted["height"])
                if width < min_dimension or height < min_dimension:
                    continue

                ext = extracted["ext"]
                out_file = output_dir / f"p{page_index + 1:03d}_img{img_order:02d}_{width}x{height}.{ext}"
                out_file.write_bytes(extracted["image"])
                saved.append(out_file)
    finally:
        doc.close()
    return saved


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="从参考文献 PDF 中提取嵌入位图资源")
    parser.add_argument("pdf", help="输入 PDF 文件路径")
    parser.add_argument("-o", "--output", default="./extracted_figures", help="输出目录")
    parser.add_argument("--min-size", type=int, default=100, help="最小宽高像素阈值")
    return parser


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    pdf_path = Path(args.pdf).resolve()
    if not pdf_path.is_file():
        print(f"[ERROR] PDF 文件不存在: {pdf_path}", file=sys.stderr)
        return 2

    try:
        saved = extract_embedded_images(pdf_path, Path(args.output).resolve(), args.min_size)
    except RuntimeError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    print(f"[OK] 从 {pdf_path.name} 共提取 {len(saved)} 幅嵌入图像 -> {Path(args.output).resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
