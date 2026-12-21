[简体中文](README.md) · [English](README.en.md)

# Skia Vector

### Clear, beautiful vector graphics from AI, drawn with Python + Skia

> Understand what you mean first. Then make it beautiful.

`skia-vector` is a practical drawing skill for AI agents: **a working guide, a set of runnable tools, and two complete examples**. Just say “make a vector graphic: …” and it first understands the subject, mood and purpose, then draws it from scratch with Python + Skia. You get crisp SVG and PDF artwork that scales without loss, a PNG preview, and reproducible source.

It does not call a raster image model or fill in a template: every picture is built in code from paths, gradients and type. That makes it a good fit for posters, covers, illustrations and scientific schematics. Changing a colour, rewriting a label or making a new version is as simple as editing the code and running it again.

**Where it works:** tested in DSH. It also works with Codex and other assistants that support Agent Skills. The skill needs only Python and `skia-python`; it uses no DSH-only APIs. Both DSH and Codex read skills from `~/.agents/skills` (see the [Codex documentation](https://developers.openai.com/codex/skills)), so that is where to install it.

## Two original demos

### Bioinspired fog harvesting · Drinking the Fog (English scientific schematic)

[![Drinking the Fog: a three-panel scientific schematic moving from fog on a Namib dune, to a wettability-patterned beetle surface, to a bioinspired fog harvester.](examples/drinking-the-fog/out/drinking-the-fog.png)](examples/drinking-the-fog/README.md)

*A desert beetle uses hydrophilic bumps on its back as a fog catcher. The figure tells one design story from dune to microsurface to a bioinspired harvester, with one colour code throughout: coral for hydrophilic, petrol for hydrophobic, cyan for water.*

All labels and the separate design notes are in English. The mechanism follows a simplified classic hypothesis; the figure note says “not to scale”. Full references and caveats are in the [English design notes](examples/drinking-the-fog/README.md).

[Source](examples/drinking-the-fog/fog_harvester.py) · [SVG](examples/drinking-the-fog/out/drinking-the-fog.svg) · [PDF](examples/drinking-the-fog/out/drinking-the-fog.pdf) · [PNG preview](examples/drinking-the-fog/out/drinking-the-fog.png)

### Winter Solstice · modern Eastern vector poster

[![Winter Solstice: in a deep teal night, a golden sun rises behind layered mountains, broken gold reflections cross the lake, and a small boat heads toward the light.](examples/winter-solstice/out/winter-solstice.png)](examples/winter-solstice/README.md)

*The winter solstice is not only the longest night, but a turning point when light returns. Deep teal, a warm gold sun, mountain reflections and a small boat heading toward light are paired with large Chinese serif type, a vermilion seal and a vertical inscription. Even the paper grain is made of vector dots.*

[Full design notes](examples/winter-solstice/README.md) · [Source](examples/winter-solstice/poster.py) · [SVG](examples/winter-solstice/out/winter-solstice.svg) · [PDF](examples/winter-solstice/out/winter-solstice.pdf) · [PNG preview](examples/winter-solstice/out/winter-solstice.png)

## How it makes a picture better

- **Understand first, draw second.** It separates what you asked for, how it should feel, and who will see it. A winter solstice, for example, is not just “cold”: it is the longest night and the first turn back toward light. That idea shapes every choice that follows.
- **One focal point, clear levels.** Each image gets one hero, then lets whitespace, light and scale set the order of attention. Decoration should do a job; the best details grow out of the subject.
- **Drawn with Python + Skia.** Paths, gradients, type and clipping are all created in code. Fog, reflections, contour lines and paper grain can all be genuinely vector.
- **Finished only after looking at the render.** At least two rounds of “draw → critique → revise → look again”. Then it checks for typos, overlaps and clipping, confirms the vector files contain no raster images, and compares output in a different renderer.

## Install

The same steps work for DSH and Codex: put the skill in `~/.agents/skills/skia-vector`.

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

## Use

Once installed, ask in DSH or Codex:

> Make a vector poster for “Grain Buds”: a vertical poster in young wheat greens, with whitespace and a modern Eastern feel.

You can also mention `skia-vector` by name. Requests for a vector graphic, vector poster, vector illustration or vector cover load the skill by default. If you explicitly ask for hand-written SVG, only want an existing `.svg` edited, or name another skill, your instruction wins. A typical delivery is SVG, PDF, a PNG preview and runnable source.

## What's inside

| Path | Contents |
|---|---|
| [`SKILL.md`](SKILL.md) | The AI's working guide: how to understand the brief, draw, and verify the result |
| [`references/`](references/) | Design guidance, colour and type rules, and copy-ready Skia recipes |
| [`scripts/`](scripts/) | Reusable drawing, export and vector-checking tools |
| [`examples/drinking-the-fog/`](examples/drinking-the-fog/) | English scientific schematic: source, English notes, SVG / PDF / PNG |
| [`examples/winter-solstice/`](examples/winter-solstice/) | Winter Solstice poster: source, design notes, SVG / PDF / PNG |

## Environment and fonts

- Tested on Windows 11 · Python 3.13.3 · skia-python 144.1; calls and verification for this version were run in DSH. Codex compatibility rests on its standard Agent Skills discovery: the same directory and the same `SKILL.md` format.
- Drawing needs only Python and `skia-python`; `pymupdf` is optional for deeper PDF checks.
- Winter Solstice uses Noto Serif SC VF, Bahnschrift and Georgia; Drinking the Fog uses Arial and Georgia Italic. Font files are not bundled. On non-Windows systems, switch to installed fonts and inspect the render again; `skia_kit.find_font()` gives a clear error when a font is missing.
- Both demos are original concept pieces. Winter Solstice does not represent a real event or year. Drinking the Fog is a simplified scientific schematic explicitly marked “not to scale”; it is not experimental data or a performance claim.

---

May every “make a vector graphic” be understood before it is made beautiful.
