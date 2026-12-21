[简体中文](README.md) · [English](README.en.md)

# Skia Vector

### Real vector graphics from AI, drawn with Python + Skia

> Understand the prompt first. Then make it beautiful.

![Winter Solstice — an original vector poster: a golden sun rises behind layered mountains in a deep teal night, broken gold reflections cross the lake, and a small boat heads toward the light.](examples/winter-solstice/out/winter-solstice.png)

<p align="center"><sub>Winter Solstice · The Longest Night Ends, the First Light Returns — an original vector poster drawn from scratch with this skill. The image above is a PNG preview; the SVG and PDF deliverables scale without loss.</sub></p>

`skia-vector` is a Chinese-language AI drawing skill for DeepSeek Harness (DSH). When you ask it to make a vector graphic, it does not call a raster image model, collage stock assets, or copy a generic SVG template. It first understands the brief, then writes Python + Skia code to draw the artwork from scratch, and finally delivers genuine vector files that scale cleanly.

## Demo 02 · Drinking the Fog — an English-language scientific schematic

[![Drinking the Fog: a three-panel Nature-style schematic moving from fog on a Namib dune, to a wettability-patterned beetle surface, to a bioinspired fog harvester.](examples/drinking-the-fog/out/drinking-the-fog.png)](examples/drinking-the-fog/README.md)

<p align="center"><sub><b>Drinking the Fog</b> · Figure 02 — a Nature-style conceptual schematic with all-English labels. The image above is the 1800×1200 PNG preview; the SVG and PDF deliverables scale without loss.</sub></p>

The new English-language demo turns to **bioinspired fog harvesting**. On a Namib dune at dawn, onshore fog reaches a desert beetle. In the classic wettability-contrast model, hydrophilic summits on its back catch water droplets while hydrophobic valleys leave a clear path for them to roll off toward the mouth. A conceptual collector borrows the rule: alternating wettable and non-wettable stripes let captured fog grow, merge and drain by gravity into a funnel and a vial of clean water.

One scale chain carries the argument — **a · landscape** (“Fog arrives on the wind”) → **b · microsurface** (“A surface that sorts water”) → **c · device** (“From surface to harvester”). Coral consistently means hydrophilic, deep petrol means hydrophobic and cyan means water. The progression in b runs right-to-left (CATCH → GROW → COALESCE → ROLL OFF → to mouth) so it agrees with the beetle facing left in a. Every visible word is in English: a warm-paper grid, sans-serif type, fine leaders and a clear figure number give it the restraint of a journal graphic abstract. The classic, simplified hypothesis and its open questions are stated explicitly in the figure note and in the [English design notes](examples/drinking-the-fog/README.md).

**Read the process:** [English design notes, brief and full iteration log](examples/drinking-the-fog/README.md) · [drawing source](examples/drinking-the-fog/fog_harvester.py)

**Deliverables:** [SVG](examples/drinking-the-fog/out/drinking-the-fog.svg) · [PDF](examples/drinking-the-fog/out/drinking-the-fog.pdf) · [PNG preview](examples/drinking-the-fog/out/drinking-the-fog.png)

**Verification:** 1800 × 1200 canvas. One `draw` function produces byte-identical SVG / PDF / PNG on rerun. SVG: 419 paths, 605 ellipses, 8 rectangles, 37 linear and 54 radial gradients, `<image> × 0`, `<text> × 0`. PDF: one 1800 × 1200 pt page, 724 vector drawing operations, zero raster XObjects, 14 embedded Type0 fonts. Edge (SVG) and PyMuPDF (PDF) renders matched the Skia preview by eye.

## Design philosophy

- **Understand before drawing.** Separate the literal request, the implied mood, and the context. Turn that reading into a one-sentence design thesis before choosing a motif, composition, palette, type, and details.
- **One focal point, three levels of hierarchy.** The largest, brightest, heaviest element belongs to the theme. Whitespace is an active part of the composition, not space left over.
- **Details should grow from the subject.** A winter solstice can be expressed through a solar-path dial, ecliptic longitude, and a 24-term wheel; mountains can carry contour lines; water can hold a mirrored reflection; paper grain can be made of tiny vector dots. No unrelated decoration.
- **Vectors are not filters.** Every mark is built from paths, geometry, gradients, glyphs, and clipping. PNG is only a preview and never sneaks into the vector deliverables.
- **A piece is not finished until you have looked at the render.** At least two rounds of render → critique → revise → inspect again, followed by vector-purity checks, cross-renderer comparison, and a byte-for-byte reproducibility test.

## Workflow

| Stage | What happens |
|---|---|
| Read | Explicit requirements / implied emotion / use and audience / symbolic translation / factual boundaries. Write the design thesis first. |
| Direct | Strong hero, style definition, colour roles (about 60 / 30 / 10), composition, type hierarchy, and detail motifs. |
| Draw | Program the artwork with Skia paths, gradients, glyphs, and layers. One drawing function exports several formats. |
| Iterate | Squint test, mirror test, grayscale test, zoom inspection, semantic read-back. Revise against specific problems. |
| Verify | SVG with no raster and no live-font dependency; PDF with no embedded raster; consistent across renderers; reproducible on rerun. |

The fuller design method, colour and type guidance, and iteration notes live in the [design playbook](references/design-playbook.md). Tested API recipes are in the [Skia recipes](references/skia-recipes.md). Both reference documents are written in Chinese.

## Install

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

Start a new DSH session and ask for a vector graphic — for example, “作矢量图：……” (“make a vector graphic: …”).

The trigger phrases in the skill description are “作矢量图 / 画矢量图 / 矢量海报 / 矢量插画 / 矢量封面”. Whenever the request is a “矢量图” (vector graphic), this skill loads by default. If you explicitly name another skill, ask for hand-written SVG, or only want an existing `.svg` edited, your instruction wins. `pymupdf` is an optional PDF-verification dependency, not a drawing dependency.

## What it delivers

- **SVG** — the primary vector deliverable. It carries a `viewBox`, text is converted to outlines, and there are no `<image>`, `data:image`, or `<foreignObject>` nodes, so the artwork does not lose its fonts on another machine.
- **PDF** — a single-page vector document with metadata and zero embedded raster images, suitable for viewing, sharing, and scaling.
- **PNG** — a raster preview from the same drawing function, ready to view or publish directly.
- **Reproducible source** — the full Skia drawing script, design notes, and verification tool. Change a value, rerun, and get the next version.

## What's inside

| File / directory | Contents |
|---|---|
| [`SKILL.md`](SKILL.md) | Main skill in Chinese: scope, six-stage workflow, aesthetic rules, technical constraints, and delivery criteria |
| [`references/design-playbook.md`](references/design-playbook.md) | Design playbook: three-level prompt reading, turning adjectives into visual parameters, composition, colour, critique tests, and a demo retrospective |
| [`references/skia-recipes.md`](references/skia-recipes.md) | Skia recipes: reusable code for variable fonts, gradients, paths, clipping, export, and troubleshooting |
| [`scripts/skia_kit.py`](scripts/skia_kit.py) | Reusable helpers for colour, gradients, typesetting, glows, and three-format export |
| [`scripts/check_vector.py`](scripts/check_vector.py) | Verifier for SVG structure and for PDF pages, raster images, vector operators, and fonts |
| [`examples/drinking-the-fog/`](examples/drinking-the-fog/) | English-language scientific schematic example: three-scale panels, all-English labels, source, design notes, and SVG / PDF / PNG |
| [`examples/winter-solstice/`](examples/winter-solstice/) | Complete Winter Solstice example: source, prompt, design notes, and SVG / PDF / PNG |

## Demo 01 · Winter Solstice

Prompt (an original concept written to demonstrate the skill):

> Make a vertical vector poster for Winter Solstice: in a deep teal night, a golden sun rises behind layered mountains; broken gold reflections cross the lake, and a small boat heads toward the light. Modern Eastern sensibility, restrained, elegant, with room to breathe.

The picture treats the winter solstice not merely as “cold winter”, but as its more moving turning point: **the longest night is also the beginning of returning light**. A deep teal night sets the stage; the first sun, in apricot through terracotta, is the warm focal point. Three mountain ridges, contour lines, and a mirrored reflection build depth. A lone boat heading toward the light and a small lantern at its bow are tiny but certain human warmth inside a cool world. Large Song-style type, a vermilion seal reading “一阳来复” (the first yang returns), a vertical inscription, the Sun’s ecliptic longitude of 270°, and a 24-division solar-term dial give the modern Eastern character both lineage and order.

**Read the process:** [full prompt analysis, design notes, and two rounds of iteration](examples/winter-solstice/README.md) · [drawing source](examples/winter-solstice/poster.py)

**Deliverables:** [SVG](examples/winter-solstice/out/winter-solstice.svg) · [PDF](examples/winter-solstice/out/winter-solstice.pdf) · [PNG preview](examples/winter-solstice/out/winter-solstice.png)

Reproduce locally:

```powershell
cd examples/winter-solstice
python poster.py --out out
python check_vector.py out
```

**Verification:** 1200 × 1600 canvas. Rerunning the same drawing function produces byte-identical SVG, PDF, and PNG files. Measured SVG structure: `path × 630`, `ellipse × 1314`, `rect × 8`; `<image> × 0`, `<text> × 0`. The PDF is one page of 1200 × 1600 pt with 1727 vector drawing operations and zero embedded raster images. In addition to Skia’s own preview, the SVG was rendered by headless Edge and the PDF by PyMuPDF; the content, colours, and positions visually match. Chinese glyphs in the PDF are Type3 vector outlines; if a print workflow requires all text converted to outlines, use the SVG.

## Environment

- Tested on Windows 11 · Python 3.13.3 · skia-python 144.1.
- Drawing depends only on Python and `skia-python`; `pymupdf` is optional for deeper PDF verification.
- Winter Solstice uses system fonts Noto Serif SC VF, Bahnschrift, and Georgia; Drinking the Fog uses Arial and Georgia Italic. Font files are not bundled. On non-Windows systems, substitute installed equivalents and inspect the render again; `skia_kit.find_font()` raises a clear error when a font is missing.
- Both examples are original concept artwork. Winter Solstice does not represent a real event or a particular year. Drinking the Fog follows a simplified classic hypothesis, is labelled not to scale, and is not presented as experimental data or as a performance claim.

---

May every “make a vector graphic” be understood before it is made beautiful.
