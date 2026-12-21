"""skia_kit — 一组小而可靠的 Python + Skia 矢量绘图辅助函数。

设计取向：
* 画图单位是逻辑像素；同一个 ``draw(canvas)`` 可同时导出 SVG、PDF、PNG。
* 只依赖 skia-python；不把位图、滤镜或字体贴图塞进最终矢量文件。
* SVG 使用 ``kConvertTextToPaths_Flag``，文字转为轮廓，跨机器打开不丢字。
* PNG 只是预览；SVG / PDF 才是矢量成品。

导入方式::

    import sys
    sys.path.insert(0, r"...\\skia-vector\\scripts")
    import skia_kit as k

已用 skia-python 144.1 / Python 3.13 / Windows 11 实测。
"""
from __future__ import annotations

from functools import lru_cache
import math
import os
from pathlib import Path
import re
from typing import Callable, Iterable, Mapping, Sequence

import skia

__all__ = [
    "rgba", "fill", "stroke", "with_shader",
    "linear_gradient", "radial_gradient", "sweep_gradient",
    "typeface", "font", "find_font", "font_roots",
    "text_width", "draw_text", "tracked_text", "vertical_text",
    "export_poster", "spark_path",
]


# ---------------------------------------------------------------------------
# 颜色与画笔
# ---------------------------------------------------------------------------
def rgba(value, alpha: float = 1.0) -> int:
    """把 ``#RRGGBB``、``#RGB`` 或 ``(r, g, b)`` 变成带透明度的 Skia 颜色。"""
    if isinstance(value, str):
        h = value.strip().lstrip("#")
        if len(h) == 3:
            h = "".join(ch * 2 for ch in h)
        if len(h) == 8:  # 允许 #RRGGBBAA
            value, extra = h[:6], int(h[6:], 16)
            alpha = alpha * extra / 255.0
            h = value
        if len(h) != 6:
            raise ValueError(f"颜色必须是 #RGB / #RRGGBB：{value!r}")
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    else:
        r, g, b = [int(v) for v in value[:3]]
    a = int(round(255 * max(0.0, min(1.0, float(alpha)))))
    return skia.ColorSetARGB(a, r, g, b)


def fill(color: str | tuple[int, int, int], alpha: float = 1.0, *, shader=None) -> skia.Paint:
    """填充画笔。传入 ``shader`` 时忽略 color。"""
    p = skia.Paint(AntiAlias=True)
    p.setStyle(skia.Paint.kFill_Style)
    p.setColor(rgba(color, alpha))
    if shader is not None:
        p.setShader(shader)
    return p


def stroke(
    color: str | tuple[int, int, int],
    width: float = 1.0,
    alpha: float = 1.0,
    *,
    cap: str = "round",
    join: str = "round",
    shader=None,
) -> skia.Paint:
    """描边画笔；默认圆头圆角，适合手绘感的细线。"""
    p = skia.Paint(AntiAlias=True)
    p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(float(width))
    p.setColor(rgba(color, alpha))
    p.setStrokeCap({"round": skia.Paint.kRound_Cap, "butt": skia.Paint.kButt_Cap,
                    "square": skia.Paint.kSquare_Cap}[cap])
    p.setStrokeJoin({"round": skia.Paint.kRound_Join, "miter": skia.Paint.kMiter_Join,
                     "bevel": skia.Paint.kBevel_Join}[join])
    if shader is not None:
        p.setShader(shader)
    return p


def with_shader(paint: skia.Paint, shader) -> skia.Paint:
    """给已有画笔挂上 shader 并返回同一支画笔（链式便利函数）。"""
    paint.setShader(shader)
    return paint


# ---------------------------------------------------------------------------
# 渐变
# ---------------------------------------------------------------------------
def _normalise_stops(stops: Iterable) -> tuple[list[float], list[int]]:
    positions: list[float] = []
    colors: list[int] = []
    for item in stops:
        if len(item) == 2:
            pos, color = item
            alpha = 1.0
        else:
            pos, color, alpha = item
        positions.append(float(pos))
        colors.append(rgba(color, alpha))
    if len(colors) < 2 or len(positions) != len(colors):
        raise ValueError("渐变至少需要两个色标：(pos, color[, alpha])")
    if any(b < a for a, b in zip(positions, positions[1:])):
        raise ValueError(f"渐变色标位置必须单调不减：{positions}")
    return positions, colors


def linear_gradient(points: Sequence[Sequence[float]],
                    stops: Iterable) -> skia.Shader:
    """两点线性渐变。``points=[(x0,y0),(x1,y1)]``，``stops=[(0,'#...'), ...]``。"""
    (x0, y0), (x1, y1) = points
    positions, colors = _normalise_stops(stops)
    return skia.GradientShader.MakeLinear(
        [skia.Point(float(x0), float(y0)), skia.Point(float(x1), float(y1))],
        colors, positions,
    )


def radial_gradient(center: Sequence[float], radius: float,
                    stops: Iterable) -> skia.Shader:
    """径向渐变；末色标通常设为透明，铺在深色底上会得到柔和光晕。"""
    positions, colors = _normalise_stops(stops)
    return skia.GradientShader.MakeRadial(
        skia.Point(float(center[0]), float(center[1])), float(radius),
        colors, positions,
    )


def sweep_gradient(center: Sequence[float], stops: Iterable,
                   start_deg: float = 0.0, end_deg: float = 360.0) -> skia.Shader:
    """角度渐变（例如给圆盘上色）；角度从三点钟方向顺时针计。"""
    positions, colors = _normalise_stops(stops)
    return skia.GradientShader.MakeSweep(
        float(center[0]), float(center[1]), colors, positions,
        skia.TileMode.kClamp, float(start_deg), float(end_deg),
    )


# ---------------------------------------------------------------------------
# 字体与排版
# ---------------------------------------------------------------------------
def font_roots(extra_dirs: Sequence[str | os.PathLike] = ()) -> list[Path]:
    """返回当前平台的常见字体目录（存在者才返回）。"""
    roots: list[Path] = []
    env_dirs = os.environ.get("SKIA_VECTOR_FONT_DIR", "")
    roots += [Path(p).expanduser() for p in env_dirs.split(os.pathsep) if p.strip()]
    roots += [Path(p).expanduser() for p in extra_dirs]
    home = Path.home()
    if os.name == "nt":
        win = Path(os.environ.get("WINDIR", r"C:\Windows"))
        roots += [win / "Fonts", home / "AppData/Local/Microsoft/Windows/Fonts"]
    elif os.uname().sysname == "Darwin":  # type: ignore[attr-defined]
        roots += [Path("/System/Library/Fonts"), Path("/Library/Fonts"),
                  home / "Library/Fonts"]
    else:
        roots += [Path("/usr/share/fonts"), Path("/usr/local/share/fonts"),
                  home / ".local/share/fonts", home / ".fonts"]
    seen: set[Path] = set()
    out: list[Path] = []
    for r in roots:
        r = r.resolve() if r.exists() else r
        if r.is_dir() and r not in seen:
            seen.add(r)
            out.append(r)
    return out


@lru_cache(maxsize=16)
def _font_index(roots: tuple[str, ...]) -> dict[str, str]:
    index: dict[str, str] = {}
    for root in roots:
        base = Path(root)
        for dirpath, _dirnames, filenames in os.walk(base):
            for name in filenames:
                low = name.lower()
                if low.endswith((".ttf", ".ttc", ".otf", ".otc")):
                    index.setdefault(low, str(Path(dirpath) / name))
    return index


def find_font(candidates: Sequence[str],
              extra_dirs: Sequence[str | os.PathLike] = ()) -> str:
    """按优先顺序寻找字体文件；找不到时给出可操作的错误信息。

    ``candidates`` 可以是绝对路径，或字体文件名（大小写不敏感）。
    也可通过环境变量 ``SKIA_VECTOR_FONT_DIR``（多个目录用 os.pathsep 分隔）补充。
    """
    for name in candidates:
        p = Path(name).expanduser()
        if p.is_file():
            return str(p.resolve())
    roots = font_roots(extra_dirs)
    index = _font_index(tuple(str(r) for r in roots))
    for name in candidates:
        low = Path(name).name.lower()
        if low in index:
            return index[low]
        if low.endswith((".ttf", ".ttc", ".otf", ".otc")):
            stem = Path(low).stem.lower()
            for k, v in index.items():
                if Path(k).stem.lower() == stem:
                    return v
    raise FileNotFoundError(
        "未找到字体：%s\n已搜索：%s\n可把字体放到这些目录，或用环境变量 "
        "SKIA_VECTOR_FONT_DIR 指定额外目录。"
        % (", ".join(candidates), "; ".join(map(str, roots)) or "（无）")
    )


@lru_cache(maxsize=64)
def typeface(path: str, weight: float | None = None):
    """载入字体；若为含 wght 轴的可变字体，可克隆出指定字重。

    例：NotoSerifSC-VF.ttf 的默认字重很细，可传 ``weight=680`` 得到醒目的标题。
    静态字体、无 wght 轴的字体自动忽略 weight。
    """
    tf = skia.Typeface.MakeFromFile(str(path))
    if tf is None:
        raise RuntimeError(f"Skia 无法读取字体：{path}")
    if weight is None:
        return tf
    try:
        axes = list(tf.getVariationDesignParameters())
        wght = next((a for a in axes if int(a.tag) == 0x77676874), None)
        if wght is None:
            return tf
        val = float(max(wght.min, min(wght.max, float(weight))))
        coords = skia.FontArguments.VariationPosition.Coordinates(
            [skia.FontArguments.VariationPosition.Coordinate(0x77676874, val)]
        )
        args = skia.FontArguments()
        args.setVariationDesignPosition(
            skia.FontArguments.VariationPosition(coords)
        )
        cloned = tf.makeClone(args)
        return cloned if cloned is not None else tf
    except (AttributeError, TypeError, RuntimeError):
        # 静态字体：忽略字重请求，绘图不因此失败。
        return tf


@lru_cache(maxsize=128)
def font(path: str, size: float, weight: float | None = None) -> skia.Font:
    """返回可直接用于 draw_text / canvas.drawString 的字体对象。"""
    f = skia.Font(typeface(str(path), weight), float(size))
    try:
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
    except (AttributeError, TypeError):
        pass
    return f


def text_width(f: skia.Font, text: str, tracking: float = 0.0) -> float:
    """文本总宽（tracking 为相邻字符额外间距，可能为负）。"""
    if not text:
        return 0.0
    return sum(f.measureText(ch) for ch in text) + tracking * (len(text) - 1)


def draw_text(canvas: skia.Canvas, text: str, x: float, baseline: float,
              f: skia.Font, paint: skia.Paint, align: str = "left") -> float:
    """用基线坐标绘制整段文本（保留字形天然字距），返回字符串宽度。"""
    w = f.measureText(text)
    dx = x - (w / 2 if align == "center" else w if align == "right" else 0.0)
    canvas.drawString(text, dx, baseline, f, paint)
    return w


def tracked_text(canvas: skia.Canvas, text: str, x: float, baseline: float,
                 f: skia.Font, paint: skia.Paint, tracking: float = 0.0,
                 align: str = "left") -> float:
    """字距可调的文本。适合小号英文眉题、栏目字样；中文大字通常不需要。"""
    total = text_width(f, text, tracking)
    start = x - (total / 2 if align == "center" else total if align == "right" else 0.0)
    cursor = start
    for ch in text:
        w = f.measureText(ch)
        canvas.drawString(ch, cursor, baseline, f, paint)
        cursor += w + tracking
    return total


def vertical_text(canvas: skia.Canvas, text: str, x_center: float, top: float,
                  f: skia.Font, paint: skia.Paint, *,
                  step: float | None = None, align: str = "center") -> float:
    """中文竖排：每个字符居中到 x_center，``top`` 是首字 em 框顶边。

    ``step`` 是相邻字的基线步进（默认 1.25 倍字号）。空格按半格推进。
    返回最后一字的基线 y。支持 ``align='left'|'center'|'right'`` 以 x_center 为基准。
    """
    size = f.getSize()
    step = size * 1.25 if step is None else float(step)
    metrics = f.getMetrics()
    first_baseline = top - metrics.fAscent
    baseline = first_baseline
    cells = 0.0
    for ch in text:
        if ch.isspace():
            cells += 0.55
            baseline = first_baseline + cells * step
            continue
        w = f.measureText(ch)
        dx = x_center - (w / 2 if align == "center" else w if align == "right" else 0.0)
        canvas.drawString(ch, dx, baseline, f, paint)
        cells += 1.0
        baseline = first_baseline + cells * step
    return baseline - step


# ---------------------------------------------------------------------------
# 小几何工具
# ---------------------------------------------------------------------------
def spark_path(x: float, y: float, r: float, pinch: float = 0.16) -> skia.Path:
    """四尖星（四段二次曲线向内收），适合星芒与高光。"""
    q = r * pinch
    p = skia.Path()
    p.moveTo(x, y - r)
    p.quadTo(x + q, y - q, x + r, y)
    p.quadTo(x + q, y + q, x, y + r)
    p.quadTo(x - q, y + q, x - r, y)
    p.quadTo(x - q, y - q, x, y - r)
    p.close()
    return p


# ---------------------------------------------------------------------------
# 导出：一份绘制函数 → SVG / PDF / PNG
# ---------------------------------------------------------------------------
def export_poster(
    draw_fn: Callable[[skia.Canvas], None],
    width: float,
    height: float,
    out_dir: str | os.PathLike,
    basename: str,
    *,
    title: str = "",
    author: str = "",
    subject: str = "",
    keywords: str = "",
    svg: bool = True,
    pdf: bool = True,
    png: bool = True,
    png_scale: float = 1.0,
) -> dict[str, Path]:
    """用同一套绘制指令导出海报。

    * SVG：``kConvertTextToPaths_Flag`` 把字转成轮廓；纯矢量，跨机器展示一致。
    * PDF：单页；Skia 将笔画、渐变与字形矢量写入文档，并附元数据。
    * PNG：把同一 draw_fn 画到光栅表面，用于快速目检，不参与矢量成品。
    * ``png_scale`` 可只放大 PNG 预览（如 2.0），不影响 SVG/PDF 坐标。

    注意：draw_fn 会被调用三次，应该完全是确定性的；不要在其中写文件或改全局状态。
    """
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    W, H = float(width), float(height)

    if svg:
        path = out / f"{basename}.svg"
        stream = skia.FILEWStream(str(path))
        try:
            canvas = skia.SVGCanvas.Make(
                skia.Rect.MakeWH(W, H), stream,
                skia.SVGCanvas.kConvertTextToPaths_Flag,
            )
            if canvas is None:
                raise RuntimeError("SVGCanvas.Make 返回了空画布")
            draw_fn(canvas)
            del canvas
        finally:
            stream.flush()
            del stream
        if not path.exists() or path.stat().st_size == 0:
            raise RuntimeError(f"SVG 导出为空：{path}")
        # skia-python 144.1 的 SVGCanvas 只写 width/height。补上 viewBox，
        # 让 SVG 在缩放、排版或置入网页时仍可按比例自适应。
        svg_source = path.read_text(encoding="utf-8")
        if not re.search(r'<svg\b[^>]*\bviewBox\s*=', svg_source):
            svg_source = re.sub(
                r"<svg\b",
                f'<svg viewBox="0 0 {W:g} {H:g}"',
                svg_source, count=1,
            )
            path.write_text(svg_source, encoding="utf-8", newline="\n")
        paths["svg"] = path

    if pdf:
        path = out / f"{basename}.pdf"
        meta = skia.PDF.Metadata()
        meta.fTitle, meta.fAuthor = title, author
        meta.fSubject, meta.fKeywords = subject, keywords
        meta.fCreator = "skia-vector / skia-python"
        meta.fProducer = "Skia PDF"
        meta.fRasterDPI = 72
        stream = skia.FILEWStream(str(path))
        doc = skia.PDF.MakeDocument(stream, meta)
        if doc is None:
            raise RuntimeError("PDF.MakeDocument 返回了空文档")
        try:
            canvas = doc.beginPage(W, H)
            draw_fn(canvas)
            doc.endPage()
        finally:
            doc.close()
            del doc, stream
        if not path.exists() or path.stat().st_size == 0:
            raise RuntimeError(f"PDF 导出为空：{path}")
        paths["pdf"] = path

    if png:
        path = out / f"{basename}.png"
        scale = float(png_scale)
        surface = skia.Surface(int(round(W * scale)), int(round(H * scale)))
        canvas = surface.getCanvas()
        canvas.clear(rgba("#000000"))
        canvas.scale(scale, scale)
        draw_fn(canvas)
        image = surface.makeImageSnapshot()
        image.save(str(path), skia.kPNG)  # skia-python 的 save 成功时返回 None
        if not path.exists() or path.stat().st_size == 0:
            raise RuntimeError(f"PNG 导出失败：{path}")
        paths["png"] = path

    return paths
