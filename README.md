[简体中文](README.md) · [English](README.en.md)

# Skia Vector

### 让 AI 用 Python + Skia 画清晰、好看的矢量图

> 先读懂你的意思，再把画画漂亮。

`skia-vector` 是给 AI 用的一套矢量绘图技能：**一份工作说明、一组可运行的工具、两个完整示例**。你只要说“作矢量图：……”，它会先弄懂主题、氛围和用途，再用 Python + Skia 从零画出来，交付放大不糊的 SVG / PDF、PNG 预览和能复现的源码。

它不调用位图生成模型，也不套模板：画面由代码里的路径、渐变和文字一层层画成，适合海报、封面、插画、科学示意图等。想改颜色、改文案或重画，也只需改代码再跑一遍。

**在哪里用**：DSH 已实测；Codex 等支持 Agent Skills 的助手也能用。这个技能只依赖 Python 与 `skia-python`，不用 DSH 专用接口。DSH 和 Codex 都从 `~/.agents/skills` 读取技能（见 [Codex 文档](https://developers.openai.com/codex/skills)），装到那里即可。

## 两个原创示例

### 仿生集雾 · Drinking the Fog（英文科学示意图）

[![Drinking the Fog：从沙丘上的甲虫、润湿性微表面，到仿生集雾装置的三面板科学示意图](examples/drinking-the-fog/out/drinking-the-fog.png)](examples/drinking-the-fog/README.md)

*一只沙漠甲虫把背上的亲水凸起当作“捕雾器”。画面从沙丘、微表面讲到仿生集水装置，用同一套颜色讲清一条设计思路：珊瑚色代表亲水，深青代表疏水，青色代表水。*

所有标签和独立说明均为英文。机制依据经典假说简化绘制，图注标明 not to scale；完整依据与讨论写在[英文设计说明](examples/drinking-the-fog/README.md)中。

[源码](examples/drinking-the-fog/fog_harvester.py) · [SVG](examples/drinking-the-fog/out/drinking-the-fog.svg) · [PDF](examples/drinking-the-fog/out/drinking-the-fog.pdf) · [PNG 预览](examples/drinking-the-fog/out/drinking-the-fog.png)

### 冬至 · 现代东方矢量海报

[![冬至：深青长夜里，金色日轮从层山后升起，湖面浮着碎金倒影，一叶小舟驶向光](examples/winter-solstice/out/winter-solstice.png)](examples/winter-solstice/README.md)

*冬至不只有最长的夜，也有“一阳来复”的转机。深青长夜、暖金日轮、层山倒影和一叶向光的小舟，配上宋体大字、朱砂印与竖排题记；纸感颗粒和倒影也都是矢量画出来的。*

[完整设计复盘](examples/winter-solstice/README.md) · [源码](examples/winter-solstice/poster.py) · [SVG](examples/winter-solstice/out/winter-solstice.svg) · [PDF](examples/winter-solstice/out/winter-solstice.pdf) · [PNG 预览](examples/winter-solstice/out/winter-solstice.png)

## 它怎么把一张图画好

- **先理解，再动笔。** 先分清你明确要什么、想要什么感觉、图给谁看。比如“冬至”不只是冷，也是黑夜最长、暖光将回的一天。想清楚这句话，再决定画什么。
- **一个重点，层次分明。** 每张图先定一个主角，再用留白、明暗和大小拉开主次。装饰要有用，细节最好从主题里长出来。
- **用 Python + Skia 画。** 路径、渐变、文字、裁剪都由代码生成；雾、倒影、山纹和纸感也能用纯矢量做出来。
- **看过渲染图才算完成。** 至少两轮“画出来 → 找问题 → 修改 → 再看”；最后检查是否有错字、重叠或裁切，矢量文件是否零位图，并用不同渲染器核对。

## 安装

下面步骤对 DSH 和 Codex 通用——把技能目录放到 `~/.agents/skills/skia-vector`。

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

## 使用

装好后，在 DSH 或 Codex 里直接说：

> 作矢量图：做一张《小满》的竖版海报，青麦色、留白、现代东方。

也可以在消息里点名 `skia-vector`。提到“矢量图”“矢量海报”“矢量插画”“矢量封面”时，它会默认加载；如果你明确要求纯手写 SVG、只改已有 `.svg`，或点名了别的技能，则听你的。默认交付 SVG、PDF、PNG 预览和可运行源码。

## 里面有什么

| 路径 | 内容 |
|---|---|
| [`SKILL.md`](SKILL.md) | 给 AI 的工作说明：怎样读懂需求、怎样画、怎样验收 |
| [`references/`](references/) | 设计方法、配色与排版、可直接复制的 Skia 配方 |
| [`scripts/`](scripts/) | 可复用的绘图、导出和矢量检查工具 |
| [`examples/drinking-the-fog/`](examples/drinking-the-fog/) | 英文科学示意图：源码、英文说明、SVG / PDF / PNG |
| [`examples/winter-solstice/`](examples/winter-solstice/) | 冬至海报：源码、设计复盘、SVG / PDF / PNG |

## 环境与字体

- 实测环境：Windows 11 · Python 3.13.3 · skia-python 144.1；当前版本的调用与验收在 DSH 中完成。Codex 兼容性的依据是其通用的 Agent Skills 读取方式：同一目录、同一 `SKILL.md` 格式。
- 作画只依赖 Python 与 `skia-python`；`pymupdf` 只用于可选的 PDF 深度检查。
- 冬至使用 Noto Serif SC VF、Bahnschrift 与 Georgia；Drinking the Fog 使用 Arial 与 Georgia Italic。字体不随仓库分发，非 Windows 环境请换成已安装的字体再看一眼成图；`skia_kit.find_font()` 会在缺字体时明确报错。
- 两个示例都是原创概念作品：一个不对应真实活动或年份；一个是明确标注 not to scale 的简化科学示意，不构成实验数据或性能结论。

---

愿每一次“作矢量图”，都先被读懂，再被画美。
