[简体中文](README.md) · [English](README.en.md)

# Skia Vector

### 让 AI 用 Python + Skia 画真正的矢量图

> 先把提示词读懂，再把它画美。

![《冬至》原创矢量海报：深青长夜里，金色日轮从层山后升起，湖面浮着碎金倒影，一叶小舟驶向光](examples/winter-solstice/out/winter-solstice.png)

<p align="center"><sub>《冬至 · 长夜将尽，一阳来复》—— 由本技能从零绘制的原创矢量海报。上图为 PNG 预览，SVG / PDF 成品可无损缩放。</sub></p>

`skia-vector` 是一份面向 DeepSeek Harness（DSH）的中文 AI 绘图技能。当你说“**作矢量图**”时，它不会调用位图生成模型、拼贴素材或套通用 SVG 模板，而是先理解题意，再写 Python + Skia 代码从零作画，最后交付可无限缩放的真矢量成品。

## 示例二 · Drinking the Fog｜英文科学示意图

[![Drinking the Fog：从沙丘上的甲虫、润湿性微表面，到仿生集雾装置的三面板科学示意图](examples/drinking-the-fog/out/drinking-the-fog.png)](examples/drinking-the-fog/README.md)

<p align="center"><sub><b>Drinking the Fog</b> · Figure 02 —— 全英文标签的 Nature 风格概念示意图。上图为 1800×1200 PNG 预览，SVG / PDF 成品可无损缩放。</sub></p>

这是本技能的第二张原创示例，采用全英文标签与独立英文说明，主题是**仿生集雾**。纳米布沙漠的清晨，雾随风抵达沙丘；甲虫背上亲水的凸起捕获水滴，疏水的谷地让水滴保持可滚动的路径；工程设计借走这条规则，让雾滴在相间的亲水 / 疏水条纹上长大、合并，再靠重力落入漏斗和样品瓶。

全图用一条尺度链讲清一个机制：**a · 景观**（“Fog arrives on the wind”）→ **b · 微表面**（“A surface that sorts water”）→ **c · 装置**（“From surface to harvester”）。珊瑚色始终代表亲水、深青代表疏水、青色代表水；b 中从右到左的 CATCH → GROW → COALESCE → ROLL OFF 保持与 a 中甲虫朝左的解剖方向一致。标题、标签、图例与脚注均为英文，采用克制的暖纸底、无衬线字、细引线和图版编号；科学示意所依据的经典假说与仍然存在的讨论，明确写在图注与 [英文设计说明](examples/drinking-the-fog/README.md) 中。

**图文过程**：[英文设计说明与完整提示词](examples/drinking-the-fog/README.md) · [绘制源码](examples/drinking-the-fog/fog_harvester.py)

**成品**：[SVG](examples/drinking-the-fog/out/drinking-the-fog.svg) · [PDF](examples/drinking-the-fog/out/drinking-the-fog.pdf) · [PNG 预览](examples/drinking-the-fog/out/drinking-the-fog.png)

**验收**：1800×1200 画幅；重跑三格式逐字节一致。SVG 实测 `path×419`、`ellipse×605`、`rect×8`，`<image>×0`、`<text>×0`；PDF 1 页 1800×1200 pt，724 条矢量绘制指令，内嵌位图 0，14 个嵌入字体均为 Type0。Edge 渲染 SVG、PyMuPDF 渲染 PDF 均与 Skia 预览一致。

## 设计观

- **先理解，再动笔。** 先分清字面要求、隐含情绪与使用场景，把理解收束成一句设计命题，再决定母题、构图、颜色、字体和细节。
- **一个焦点，三层层次。** 最大、最亮、最重的元素留给主题；留白是主动的构图，不是没填满的空地。
- **细节从主题里长出来。** 冬至可以用日轨刻度、太阳黄经和二十四节气历盘来表达；山用等高线，水用镜像倒影，纸感用极小的矢量微粒。不堆无关装饰。
- **矢量不是滤镜。** 所有图形由路径、几何、渐变、字形和裁剪构成；PNG 只做预览，不混入矢量成品。
- **看过渲染图才算完成。** 至少两轮“渲染 → 挑刺 → 修改 → 再检查”，再做矢量纯度、跨渲染器一致性和逐字节复现检查。

## 工作流

| 阶段 | 做什么 |
|---|---|
| 读懂 | 显性要求 / 隐含情绪 / 用途与受众 / 象征转译 / 事实边界；先写设计命题 |
| 定调 | 强主视觉、风格定位、色彩角色（约 60 / 30 / 10）、构图、字体层级、细节母题 |
| 作画 | 用 Skia 的路径、渐变、字形与图层编程；同一绘制函数可输出多种格式 |
| 迭代 | 眯眼测试、镜像测试、灰度测试、放大检查、语义回读；按具体问题修改 |
| 验收 | SVG 无位图、无活字依赖；PDF 无内嵌位图；跨渲染器目视一致；重跑可复现 |

更深的设计方法、配色与排版规则、迭代复盘在 [设计手册](references/design-playbook.md)；实测过的 API 在 [Skia 配方](references/skia-recipes.md)。

## 安装

**Windows PowerShell**

```powershell
git clone https://github.com/JackWangSIA/dsh-skia-vector.git "$env:USERPROFILE\.agents\skills\skia-vector"
python -m pip install skia-python
```

**macOS / Linux**

```bash
git clone https://github.com/JackWangSIA/dsh-skia-vector.git ~/.agents/skills/skia-vector
python3 -m pip install skia-python
```

启动新的 DSH 会话后，直接说：

> 作矢量图：……

技能描述里的触发词是“作矢量图 / 画矢量图 / 矢量海报 / 矢量插画 / 矢量封面”。只要你说的是“**矢量图**”，它默认加载本技能；如果你明确点名其他技能、要求纯手写 SVG 或只改已有 `.svg` 文件，则遵从你的指定。`pymupdf` 是 PDF 深度验收的可选项，不是作画依赖。

## 它交付什么

- **SVG**：首选矢量成品。带 `viewBox`，文字转为轮廓，无 `<image>`、无 `data:image`、无 `<foreignObject>`，换机器打开不丢字。
- **PDF**：单页矢量文档，带标题等元数据，零内嵌位图；适合查看、分享与缩放。
- **PNG**：与矢量同源的栅格预览，方便直接查看和发布。
- **可复现的源码**：完整的 Skia 绘制脚本、设计说明和验收脚本；改一行重跑就能得到新版本。

## 技能包含

| 文件 / 目录 | 内容 |
|---|---|
| [`SKILL.md`](SKILL.md) | 中文主技能：适用边界、六步工作流、审美守则、技术红线、交付标准 |
| [`references/design-playbook.md`](references/design-playbook.md) | 设计手册：提示词语义三层阅读、形容词转视觉参数、构图与配色、评审测试、Demo 复盘 |
| [`references/skia-recipes.md`](references/skia-recipes.md) | Skia 配方：可复制代码、可变字体、渐变、路径、裁剪、导出与踩坑表 |
| [`scripts/skia_kit.py`](scripts/skia_kit.py) | 可复用的绘图工具：颜色、渐变、排版、渐变光晕、三格式导出 |
| [`scripts/check_vector.py`](scripts/check_vector.py) | 验收器：SVG 结构检查；PDF 页数 / 位图 / 矢量绘制与字体检查 |
| [`examples/drinking-the-fog/`](examples/drinking-the-fog/) | 英文科学示意图示例 Drinking the Fog：三尺度面板、英文标签、源码、英文设计复盘与 SVG / PDF / PNG |
| [`examples/winter-solstice/`](examples/winter-solstice/) | 完整示例《冬至》：源码、提示词、设计解读、SVG / PDF / PNG |

## 示例一 · 《冬至》｜现代东方矢量海报

提示词（为演示技能而设计的原创概念）：

> 做一张《冬至》竖版矢量海报：深青长夜里，金色日轮从层山后升起，湖面浮着碎金般的倒影，一叶小舟驶向光。现代东方气质，克制、雅致、有留白。

画面没有把冬至只画成“寒冷的冬天”，而是落在它更动人的转折上：**最长的夜，也是“一阳来复”的起点**。深青长夜做底，杏橙到赤陶的初阳是暖色焦点；三重远山、等高线与镜像倒影拉出纵深；一叶驶向光的孤舟和一盏船头灯，是冷色世界里微小却确定的人间暖意。宋体大字、朱砂“一阳来复”印、竖排题记、“黄经 270°”与二十四刻度小历盘，让现代东方气质有来历、也有秩序。

**过程可查**：[完整提示词拆解、设计解读与两次迭代复盘](examples/winter-solstice/README.md) · [绘制源码](examples/winter-solstice/poster.py)

**成品**：[SVG](examples/winter-solstice/out/winter-solstice.svg) · [PDF](examples/winter-solstice/out/winter-solstice.pdf) · [PNG 预览](examples/winter-solstice/out/winter-solstice.png)

本地复现：

```powershell
cd examples/winter-solstice
python poster.py --out out
python check_vector.py out
```

**验收结果**：1200×1600 画幅；同一份绘制函数重跑，三种输出逐字节一致。SVG 实测 `path×630`、`ellipse×1314`、`rect×8`，`<image>×0`、`<text>×0`；PDF 为 1 页 1200×1600 pt，矢量绘制指令 1727 条，内嵌位图 0。除 Skia 预览外，另用 Edge 无头渲染 SVG、PyMuPDF 渲染 PDF 目视核对，内容、颜色与位置一致。PDF 中文字形是 Type3 矢量轮廓；如印厂要求文字全部转曲，优先使用 SVG。

## 环境

- 实测环境：Windows 11 · Python 3.13.3 · skia-python 144.1。
- 作画只依赖 Python 与 `skia-python`；可选 `pymupdf` 用于 PDF 深度验收。
- 《冬至》使用系统字体 Noto Serif SC VF、Bahnschrift 与 Georgia；《Drinking the Fog》使用 Arial 与 Georgia Italic。字体文件不随仓库分发，非 Windows 环境请换成已安装的对应字体并重新目检；`skia_kit.find_font()` 会在缺字体时明确报错。
- 两个示例都是原创概念作品：一个不对应真实活动或具体年份；一个遵循经典科学假说并明确标注为 not to scale 的简化示意，不构成实验数据或性能结论。

---

愿每一次“作矢量图”，都先被读懂，再被画美。
