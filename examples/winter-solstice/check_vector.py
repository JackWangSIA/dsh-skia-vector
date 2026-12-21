#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""矢量成品验收器（SVG 只依赖标准库，PDF 深检可选依赖 PyMuPDF）。

用法：
    python check_vector.py path/to/file.svg
    python check_vector.py path/to/demo/out
    python check_vector.py poster.svg poster.pdf poster.png

SVG：检查尺寸、viewBox、矢量图元、文本是否转曲、是否混入 <image> 或 data:image。
PDF：安装 pymupdf 后检查页数、页面尺寸、内嵌位图数、矢量绘制指令、字体类型。
PNG：仅核对位图预览尺寸，并提示它不属于矢量成品。

注意：这是“矢量纯度与文件健康度”门禁，不替代看渲染图做排版与美学验收。
"""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import re
import struct
import sys
import xml.etree.ElementTree as ET


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def inspect_svg(path: Path) -> tuple[bool, list[str], list[str]]:
    lines: list[str] = []
    warnings: list[str] = []
    try:
        source = path.read_text(encoding="utf-8-sig")
        root = ET.fromstring(source)
    except Exception as exc:
        return False, [f"无法解析 XML：{exc}"], warnings
    if _local(root.tag) != "svg":
        return False, [f"根元素不是 <svg>：{root.tag}"], warnings

    counts = Counter(_local(el.tag) for el in root.iter())
    images = counts.get("image", 0)
    foreign = counts.get("foreignObject", 0)
    data_images = len(re.findall(r"data:image/", source, re.IGNORECASE))
    text_nodes = counts.get("text", 0)
    vector_nodes = sum(counts.get(k, 0) for k in (
        "path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "use",
    ))
    viewbox = root.attrib.get("viewBox")
    width, height = root.attrib.get("width"), root.attrib.get("height")
    if viewbox:
        try:
            _vx, _vy, vw, vh = [float(v) for v in re.split(r"[\s,]+", viewbox.strip())]
            if vw <= 0 or vh <= 0:
                warnings.append(f"viewBox 尺寸不为正：{viewbox!r}")
        except Exception:
            warnings.append(f"viewBox 数值无法解析：{viewbox!r}")
    else:
        warnings.append("缺少 viewBox；图形不便等比缩放（skia_kit.export_poster 会自动补上）。")

    lines.append(f"画布 {width or '?'} × {height or '?'}；viewBox={viewbox or '（无）'}")
    primitive_text = " / ".join(
        f"{k}×{counts[k]}" for k in ("path", "rect", "ellipse", "circle", "line", "polygon", "polyline")
        if counts.get(k)
    )
    lines.append("图元 " + primitive_text)
    lines.append(
        f"渐变定义 linearGradient×{counts.get('linearGradient', 0)} / "
        f"radialGradient×{counts.get('radialGradient', 0)}；"
        f"clipPath×{counts.get('clipPath', 0)}；文字节点 <text>×{text_nodes}"
    )
    lines.append(f"位图引用 <image>×{images}；data:image 内嵌×{data_images}；foreignObject×{foreign}")
    if text_nodes:
        warnings.append("存在 <text> 节点：跨机展示依赖字体；交付矢量成品建议把文字转曲。")
    if images or data_images or foreign:
        return False, lines + ["未通过：发现位图或外来对象，不是纯矢量文件。"], warnings
    if vector_nodes == 0:
        return False, lines + ["未通过：没有可识别的矢量图元。"], warnings
    return True, lines + ["通过：SVG 为纯矢量图元，无内嵌位图。"], warnings


def inspect_pdf(path: Path) -> tuple[bool, list[str], list[str]]:
    lines: list[str] = []
    warnings: list[str] = []
    header = path.read_bytes()[:8]
    if not header.startswith(b"%PDF-"):
        return False, [f"不是 PDF 文件签名：{header!r}"], warnings
    try:
        import pymupdf  # type: ignore
    except ImportError:
        warnings.append("未安装 pymupdf：PDF 仅完成文件签名检查。pip install pymupdf 可做深入验收。")
        return True, ["通过（浅检）：PDF 文件头有效。"], warnings

    try:
        doc = pymupdf.open(str(path))
        if len(doc) == 0:
            return False, ["未通过：PDF 没有页面。"], warnings
        all_images = 0
        all_drawings = 0
        font_types: Counter[str] = Counter()
        rects: list[str] = []
        text_chars = 0
        for page in doc:
            all_images += len(page.get_images(full=True))
            all_drawings += len(page.get_drawings())
            for f in page.get_fonts(full=True):
                # (xref, ext, type, basefont, resource_name, encoding)
                font_types[str(f[2])] += 1
            r = page.rect
            rects.append(f"{r.width:g} × {r.height:g} pt")
            text_chars += len(page.get_text())
        title = (doc.metadata or {}).get("title", "") or "（无）"
        lines.append(f"页数 {len(doc)}；页面 {'; '.join(rects)}；标题：{title}")
        lines.append(
            f"矢量绘制指令 {all_drawings} 条；内嵌位图 XObject×{all_images}；"
            f"字体对象 {sum(font_types.values())} 个"
            f"（{', '.join(f'{k}×{v}' for k, v in sorted(font_types.items())) or '无'}）"
        )
        if text_chars:
            lines.append(f"可提取文字 {text_chars} 字符。")
        if font_types.get("Type3"):
            warnings.append("PDF 含有 Type3 字形（Skia 对可变/轮廓字体的常见输出），仍是矢量字形；印厂如要求文字转曲，可用 SVG 成品或另行转曲。")
        if all_images:
            return False, lines + ["未通过：PDF 中发现内嵌位图。"], warnings
        if all_drawings == 0:
            return False, lines + ["未通过：PDF 页面没有可识别的矢量绘制。"], warnings
        return True, lines + ["通过：PDF 为矢量页面，无内嵌位图。"], warnings
    except Exception as exc:
        return False, [f"PDF 深检失败：{type(exc).__name__}: {exc}"], warnings


def inspect_png(path: Path) -> tuple[bool, list[str], list[str]]:
    data = path.read_bytes()[:24]
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return False, ["不是 PNG 文件。"], []
    w, h = struct.unpack(">II", data[16:24])
    return True, [f"PNG {w} × {h}，{path.stat().st_size:,} bytes；仅作为光栅预览，不计入矢量成品。"], []


def inspect(path: Path):
    suffix = path.suffix.lower()
    if suffix == ".svg":
        return inspect_svg(path)
    if suffix == ".pdf":
        return inspect_pdf(path)
    if suffix == ".png":
        return inspect_png(path)
    return False, [f"不支持的检查格式：{suffix or '（无扩展名）'}"], []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="检查 SVG / PDF 的矢量纯度与文件健康度")
    ap.add_argument("paths", nargs="+", help="文件或目录（目录会检查其中的 *.svg、*.pdf、*.png）")
    args = ap.parse_args(argv)
    targets: list[Path] = []
    for token in args.paths:
        p = Path(token)
        if p.is_dir():
            targets += sorted([*p.glob("*.svg"), *p.glob("*.pdf"), *p.glob("*.png")])
        elif p.exists():
            targets.append(p)
        else:
            print(f"[缺失] {p}", file=sys.stderr)
    # 去重而保持顺序
    seen = set()
    uniq = []
    for p in targets:
        r = p.resolve()
        if r not in seen:
            seen.add(r)
            uniq.append(p)
    if not uniq:
        print("没有可检查的文件。", file=sys.stderr)
        return 2

    failed = 0
    vector_found = False
    for path in uniq:
        ok, lines, warnings = inspect(path)
        if path.suffix.lower() in (".svg", ".pdf"):
            vector_found = True
        print(f"\n{'[通过]' if ok else '[未通过]'} {path}  ({path.stat().st_size:,} bytes)")
        for line in lines:
            print("  " + line)
        for warning in warnings:
            print("  [提示] " + warning)
        if not ok:
            failed += 1
    print(f"\n合计：{len(uniq)} 个文件，{failed} 个未通过。")
    if not vector_found:
        print("未检查到 SVG / PDF 矢量成品。", file=sys.stderr)
        return 2
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
