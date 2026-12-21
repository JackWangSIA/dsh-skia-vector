# Skia 配方与避坑

以下接口均在 **Windows 11、Python 3.13.3、skia-python 144.1** 实际运行过。不同版本的签名可能不同；陌生方法先查 `__doc__` 并做最小测试，不要凭记忆写。

## 0. 环境

```powershell
python -c "import skia; print(skia.__version__)"
python -m pip install skia-python
# 可选：仅用于 PDF 深度验收 / 渲染对比，不是作画依赖
python -m pip install pymupdf
```

- 绘图库：`skia_kit.py` 只依赖 `skia-python`；demo 的 `poster.py` 只需要 Python 标准库 + `skia_kit`。
- SVG 检查器 `check_vector.py`：SVG / PNG 用标准库，PDF 深检可选 `pymupdf`。
- 本技能目录记为 `SKILL_ROOT`，即 `SKILL.md` 所在目录。

## 1. 最小骨架

```python
import sys
from pathlib import Path
import skia
import skia_kit as k   # 把 SKILL_ROOT/scripts 加入 sys.path，或复制到脚本同目录

W, H = 1200, 1600

def draw(c):                       # c: skia.Canvas，逻辑坐标 0..W, 0..H
    c.drawRect(skia.Rect.MakeWH(W, H), k.fill("#061721"))
    c.drawCircle(640, 700, 230, k.fill("#F3B875"))
    k.draw_text(c, "作画，先立意。", 84, 1400, k.font(k.find_font(["NotoSerifSC-VF.ttf"]), 72, 620),
                k.fill("#F4EAD8"))

if __name__ == "__main__":
    paths = k.export_poster(draw, W, H, Path(__file__).parent / "out", "my-poster",
                            title="作品名", author="your-name")
    print(paths)
```

`export_poster` 会用同一个 `draw` 分别绘制 SVG / PDF / PNG 三次。`draw` 必须确定、无副作用，所有随机用固定 seed。

## 2. 颜色、渐变、光晕

```python
p = k.fill("#061721")             # 填充：#RGB / #RRGGBB / (r,g,b)，alpha 为 0..1
sp = k.stroke("#EBCB92", width=1.2, alpha=0.45)   # 圆头圆角描边
k.rgba("#EBCB92", 0.45)           # -> Skia ARGB int
```

**线性渐变整个画布**

```python
p = k.fill("#061721")
p.setShader(k.linear_gradient([(0, 0), (0, H)], [
    (0.00, "#020A12"), (0.45, "#0C2C34"), (1.00, "#020A10"),
]))
c.drawRect(skia.Rect.MakeWH(W, H), p)
```

**径向光晕**（中心略暖、外缘透明；不要把末色标设成不透明，会出现圆盘硬边）

```python
glow = k.radial_gradient((793, 650), 510, [
    (0.00, "#FFD794", 0.225), (0.36, "#F3B875", 0.115),
    (0.70, "#E5A269", 0.035), (1.00, "#E5A269", 0.0),
])
c.drawCircle(793, 650, 510, k.fill("#FFD794", shader=glow))
```

**圆盘渐变**

```python
p = k.fill("#FFFFFF")
p.setShader(k.linear_gradient([(793, 442), (793, 858)], [
    (0.00, "#FFEDB7"), (0.30, "#FBD18D"), (0.61, "#F3AC70"),
    (0.84, "#E38A5F"), (1.00, "#D77353"),
]))
c.drawCircle(793, 650, 208, p)
```

`k.sweep_gradient(center, stops, start_deg=0, end_deg=360)` 也已封装并实测，可用于色环、钟面、角度分区；默认从三点钟方向起算。

**叠一层小高光而不是给整个圆提高亮**：用向内收的径向渐变 + 裁剪到圆；详见 demo `draw_orbits`。

## 3. 字体：找字体、可变字重、排版

```python
SERIF = k.find_font([
    "NotoSerifSC-VF.ttf", "NotoSerifSC-Regular.otf", "SourceHanSerifSC-Regular.otf",
    "Songti.ttc", "SimSun.ttf",
])
SANS = k.find_font(["bahnschrift.ttf", "segoeui.ttf", "Arial.ttf", "DejaVuSans.ttf"])
NUM = k.find_font(["georgia.ttf", "times.ttf", "DejaVuSerif.ttf"])
```

- `find_font` 搜索 Windows / macOS / Linux 常见字体目录，可用环境变量 `SKIA_VECTOR_FONT_DIR` 追加目录。
- 找不到时它会列出已搜索目录并报错；**不要静默使用缺中文字形的默认字体**。
- 字体文件名因版本 / 系统而异。先用 `k.font_roots()` 或文件管理器确认。可把 `NotoSerifSC-VF.ttf` 放到额外字体目录。

**设置可变字体字重**

```python
f_title = k.font(SERIF, 250, 680)   # 变量字体 wght=680；静态字体自动忽略 weight
f_small = k.font(SERIF, 17, 430)
```

NotoSerifSC-VF 的默认 `wght` 是 200（ExtraLight），看起来会非常细。要让标题有分量，必须显式指定字重并打开渲染图确认。只有 `wght` 轴被本工具克隆；其他轴或复杂 OpenType 特性需直接使用 Skia API。

**基线、整段、字距、对齐**

```python
k.draw_text(c, "北半球白昼最短之日，", 89, 1461, k.font(SERIF, 23, 410), k.fill("#ABC2B8", .92))
k.tracked_text(c, "THE WINTER SOLSTICE", 89, 468, k.font(SANS, 21.5, 500), k.fill("#EBCB92"), 5.3)
k.tracked_text(c, "冬节 · No. 22 / 24", 1116, 94.7, k.font(SERIF, 16.5, 510), k.fill("#D8B47B"), 2.2, "right")
```

- `draw_text` 的 y 是**基线**，不是文本框顶边。CJK 大字通常 glyph 顶部在基线之上约 0.88em；设计时同时检查顶部、底部与相邻元素。
- `tracked_text` 逐字画以控制字距，返回总宽度；适合小号全大写拉丁标签和字距型短中文。
- 可先算宽度：`k.text_width(f, text, tracking)`；需要段落换行时自己用 `measureText` 断行，避免标签溢出画幅。
- 中文竖排：

```python
k.vertical_text(c, "夜至此而极　昼自此而生", 1116, 404, k.font(SERIF, 24, 460),
                k.fill("#D6C7A7", .86), step=32.4)
```

`top` 为首字 em 框顶边；`step` 是基线步进（默认 1.25×字号）；`　`（U+3000）推进约半格作停顿。`align` 控制以 x 为左 / 中 / 右基准。

**字重变细 / 中文叠字问题**：如果 SVG 的文字没转曲，在不同机器可能被 fallback。`export_poster` 为 SVG 使用 `skia.SVGCanvas.kConvertTextToPaths_Flag`。若你要保留可编辑的 SVG 文字，直接调用 `SVGCanvas.Make(bounds, stream)` 不带 flag，但需自担字体依赖。

## 4. 路径、山形、clip、渐变叠山

```python
def ridge_path(anchors):
    p = skia.Path()
    p.moveTo(*anchors[0])
    for seg in anchors[1:]:
        if len(seg) == 6:
            p.cubicTo(*seg)          # (c1x,c1y,c2x,c2y,x,y)
        else:
            p.lineTo(*seg)
    return p

ridge = ridge_path([(-40, 884), (60, 868, 120, 806, 206, 800),
                    (276, 795, 327, 762, 392, 761), (1240, 840)])
closed = skia.Path(ridge)             # 复制开放脊线
closed.lineTo(1240, 1019)
closed.lineTo(-40, 1019)
closed.close()

p = k.fill("#FFFFFF")
p.setShader(k.linear_gradient([(0, 755), (0, 1019)], [
    (0.0, "#3D6A6E"), (0.34, "#2C575D"), (0.7, "#1D444B"), (1.0, "#14343E"),
]))
c.drawPath(closed, p)

# 把脊线向下平移若干像素，裁进山体，得到等高线 / 版画层叠
c.save()
c.clipPath(closed, skia.ClipOp.kIntersect, True)
for dy, alpha in [(9, .075), (21, .062), (35, .05)]:
    c.save()
    c.translate(0, dy)
    c.drawPath(ridge, k.stroke("#B9D5C8", 0.9, alpha))
    c.restore()
c.restore()
c.drawPath(ridge, k.stroke("#D8B47B", 1.35, 0.33))
```

- `clipPath` 和渐变在 SVG 中实测可用；用 `c.save()/restore()` 包住变换与 clip，保持画布状态干净。
- 山体渐变由「顶部亮、底部暗」让远山浮起；每层山顶用极细暖金勾线（alpha 约 0.25–0.35）将层与层分开。
- 使用 `skia.Path(...)` 复制后再闭合，不要破坏还要用来描边的开放 `ridge`。

## 5. 矢量细节的可靠做法

**四尖星**

```python
c.drawPath(k.spark_path(636, 208, 6.0, 0.10), k.fill("#FCE9BE", 0.70))
```

`pinch` 越小，星芒越瘦削。星野中再用很多小圆（不同半径与 alpha）作散点。

**水面倒影的圆角短线**

```python
r = skia.Rect.MakeLTRB(x0, y - thick / 2, x1, y + thick / 2)
c.drawRoundRect(r, thick / 2, thick / 2, k.fill("#F8C480", 0.36))
```

从水线往下：半宽逐渐变窄，行距逐渐变大，alpha 逐渐变小，部分行用随机间隙拆成两三段；上半段偏亮金 `#FFE3A5`，往下偏赭金 `#EFB274`。先在光柱下垫一层渐隐暖色梯形，再加这些线。全部固定 `random.Random(seed)`。**不要**用一个模糊椭圆代替水波，那样要么变位图、要么在 SVG 里不可控。

**纸感微粒**

```python
rng = random.Random(2412)
for i in range(1150):
    x, y = rng.uniform(42, W - 42), rng.uniform(42, H - 42)
    r = rng.uniform(0.30, 0.90)
    if i % 4 == 0:
        c.drawCircle(x, y, r, k.fill("#031018", rng.uniform(0.018, 0.048)))
    else:
        c.drawCircle(x, y, r, k.fill("#F8E6C5", rng.uniform(0.018, 0.050)))
```

放在景物之后、文字之前。SVG 中每个小圆会增加体积（本 demo 1150 枚约 +130KB），用几百到一千枚一般足够；不要用位图噪声或极不透明的粒子，那会像灰尘。

**其他已验证技巧**

- 倒影山影：`c.translate(0, 2*HORIZON); c.scale(1, -1); c.drawPath(MID_CLOSED, 渐变填充)`；用 `clipRect` 只让水面区域显示镜像。用渐变从顶端 alpha 0.55 到底端 0 淡出。
- 徽章 / 刻度：24、60、72 等除数生成均匀细线；主线略粗、略亮，次线短而暗。
- 淡雾：从透明到半透明浅青再到透明的竖直渐变矩形，覆盖在山脚，会把两层山「推远」。
- 星芒 / 微光：小号四尖星 + 极低透明圆光；一页只放少量，避免变成闪烁模板。

## 6. 导出格式与底层事实

`k.export_poster(...)` 已封装以下三路；想微调时可直接调用。返回 `{"svg": Path, "pdf": Path, "png": Path}`（只包含启用的格式）。

### SVG

```python
stream = skia.FILEWStream(str(svg_path))
c = skia.SVGCanvas.Make(skia.Rect.MakeWH(W, H), stream,
                        skia.SVGCanvas.kConvertTextToPaths_Flag)
draw(c)
del c                      # 关键：先销毁 canvas，缓冲内容才会完整写入
stream.flush()
del stream
```

- 实测 skia-python 144.1 的 SVG 根只有 width/height，**没有 viewBox**。`export_poster` 会在导出后自动在根 `<svg>` 补上 `viewBox="0 0 W H"`；自己手写导出时记得补。
- `kConvertTextToPaths_Flag` 把文字转成路径，SVG 没有 `<text>` 节点，不依赖本机字体。
- Skia 的 SVG 后端支持本技能用到的路径、渐变、裁剪与圆角矩形；不要默认它支持任意 Skia 特性。没试过的模糊 / 混合模式先做最小 SVG 测试并打开看。
- 输出示例结构（demo）：`path×630, ellipse×1314, rect×8; linearGradient×22, radialGradient×5, clipPath×6; image×0, text×0`。

### PDF

```python
meta = skia.PDF.Metadata()
meta.fTitle = "冬至 — 长夜将尽，一阳来复"
meta.fAuthor = "your-name"
meta.fSubject = "二十四节气 · 冬至 · 原创矢量海报"
meta.fKeywords = "冬至, 节气, 矢量图"
meta.fCreator = "skia-vector / skia-python"
meta.fProducer = "Skia PDF"
meta.fRasterDPI = 72
stream = skia.FILEWStream(str(pdf_path))
doc = skia.PDF.MakeDocument(stream, meta)
canvas = doc.beginPage(W, H)       # PDF 以 pt 为单位；demo 用 1200×1600pt
draw(canvas)
doc.endPage()
doc.close()
del canvas, doc, stream
```

- 实测 demo：1 页，1200×1600 pt，矢量绘制指令 1727 条，内嵌位图 0；可变字体文本会变为许多 Type3 字形（仍是矢量字形，可选中一部分文字）。若要求印前文字全转曲，用 SVG 或另行转曲。
- PDF 元数据要在 `MakeDocument` 时传入。demo 中 `fRasterDPI = 72`；PDF 页面的矢量性由绘制内容与后端决定，设置它不会把矢量成品变成位图。

### PNG 预览

```python
scale = 1.0
surface = skia.Surface(int(W * scale), int(H * scale))
canvas = surface.getCanvas()
canvas.clear(k.rgba("#000000"))
canvas.scale(scale, scale)
draw(canvas)
image = surface.makeImageSnapshot()
image.save(str(png_path), skia.kPNG)   # 成功时返回 None！
```

- `Image.save` 成功返回 `None` 是正常；应检查 `png_path.stat().st_size > 0`。`export_poster` 已修正并封装。
- `png_scale=2.0` 得到 2× 预览（例如 2400×3200），SVG/PDF 仍是逻辑坐标的矢量，不会变糊。
- 每次导出都用同一个 `draw`，所以 PNG 是所见即所得的预览，而不是另一个设计。

## 7. 验收与对比命令

```powershell
# SVG / PDF / PNG 健康检查；目录会检查其中三个格式
python "$env:USERPROFILE\.agents\skills\skia-vector\scripts\check_vector.py" .\out
```

**用浏览器渲染 SVG**（Edge / Chrome 路径按本机调整；确保 SVG 根有 viewBox）：

```powershell
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless=new --disable-gpu `
  --hide-scrollbars --no-first-run --force-device-scale-factor=1 --window-size=1200,1600 `
  --user-data-dir="<临时目录>" --screenshot="<qa>/svg_edge.png" "file:///<...>/out/poster.svg"
```

**用 PyMuPDF 渲染 PDF 并检查**：

```python
import pymupdf
doc = pymupdf.open("out/poster.pdf")
page = doc[0]
print(len(doc), page.rect, len(page.get_images(full=True)), len(page.get_drawings()))
page.get_pixmap(matrix=pymupdf.Matrix(1, 1), alpha=False).save("qa/pdf_mupdf.png")
```

DEMO 实测（以 1× 1200×1600 与 Skia PNG 比较）：SVG Edge 渲染平均绝对像素差 0.866 / 255（约 1.09% 像素的通道差 >16）；PDF MuPDF 渲染平均差 1.720 / 255（约 1.10% >16），差异集中在细线 / 字形抗锯齿；目视内容、颜色、位置一致。任何**缺字、缺渐变、缺元素**都不是正常抗锯齿，必须修。

## 8. 常见坑速查

| 现象 | 原因 / 修法 |
|---|---|
| `ModuleNotFoundError: skia` | 用实际要执行的同一个 Python：`python -m pip install skia-python`；检查 `python -c "import skia"` |
| 中文字体没字 / 乱码 / 显示成方块 | 字体不存在或未载入；`k.find_font` 找字体，设置 `SKIA_VECTOR_FONT_DIR`；目视确认中日韩文字 |
| 字体太细，标题没气势 | NotoSerifSC-VF 默认 200；`k.font(path,size,weight=680)`。静态字体不支持 wght，要换真粗体字体 |
| PNG 导出报“失败” | `Image.save` 返回 None；检查 path 和文件大小，不要判返回值 |
| SVG 写了一半 / XML 未闭合 | `SVGCanvas` 还在缓冲；先 `del canvas`，再 `stream.flush()`，或者直接用 `k.export_poster` |
| SVG 能放大但浏览器比例不对 | 根缺 `viewBox`；导出器已经自动补 |
| SVG 在别机字体变了 | 未转曲；使用 `kConvertTextToPaths_Flag`；检查器应报告 `<text>×0` |
| SVG 丢失光晕 / 与 PNG 不同 | 可能用了 SVG 后端不支持的滤镜或位图 shader；改为径向渐变、透明度、多层形状。对比 Edge 渲染并目视 |
| PDF 内嵌位图不为 0 | 使用了 image/drawImage、位图 shader 或某些 fallback；检查 `page.get_images()`，用矢量形状重画 |
| PDF 有 Type3 字体 | 正常：Skia 对可变字体的矢量字形输出；仍是矢量；要求全转曲时用 SVG |
| `draw` 被调了三次且星点不同 | 在 draw 里重新 seed；不要在 draw 外部用可变的 random 状态 |
| 预览一致但小字看不清 | 美学门没过；调高字号 / 对比/字重，优化版式再交付 |

## 9. 依赖与本机验证范围

- Python 3.13.3（CPython x64），Windows 11。
- `skia-python 144.1`（依赖 numpy 2.2.5、pybind11 3.1.0；`pip install skia-python` 会带）。
- 可选质检：`pymupdf` 用于 PDF 页数 / 位图 / 矢量绘制检查与渲染，Edge 无头用于 SVG 渲染对比，Pillow 用于裁切放大查看。
- 以上配方在 demo 中实际跑通；换平台或升级 Skia 后，先做一次最小绘图导出与 `check_vector.py`，以新版本实测为准。
