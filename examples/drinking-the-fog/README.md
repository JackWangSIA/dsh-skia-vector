# Drinking the Fog

### A Nature-style vector schematic — how a desert beetle turns a patterned surface into fresh water

**Demo 02 · English-language figure · skia-vector**

![Drinking the Fog: a three-panel Nature-style schematic showing fog arriving on a Namib dune, a magnified wettability-patterned beetle surface that catches, grows, coalesces and rolls off droplets, and a bioinspired fog harvester that collects fresh water](out/drinking-the-fog.png)

*1800 × 1200 concept figure. The PNG above is a preview; the SVG and PDF are the vector artwork.*

## Brief

> Make another vector graphic, also as a demo — as refined as possible. A Nature-style schematic. Pick the subject yourself and use your imagination. Use English.

The theme I chose is **bioinspired fog harvesting**. The aim was not a decorative “science-looking” poster, but a compact figure that behaves like a good journal graphic abstract: a clear claim, an unmistakable visual hierarchy, and labels that make the mechanism readable at a glance.

**Design thesis.** *A desert beetle turns a pattern of wettability into drinking water. Tell that story at three scales — dune, surface, device — in the restrained visual language of a scientific figure.*

## Reading the figure

| Panel | Scale | What it says |
|---|---|---|
| **a · Fog arrives on the wind** | Landscape | On a Namib dune at dawn, a fog bank rolls inland. A fog-basking desert beetle (*Stenocara* sp.) stands on the sunlit crest facing the wind. A coral ring marked **b** on its back points to the magnified panel. |
| **b · A surface that sorts water** | Microsurface | The classic wettability-contrast idea: fog collects on hydrophilic summits (coral) and the hydrophobic valleys stay clear of pinned water. The inset is drawn right-to-left so it keeps the beetle's orientation in panel a: **CATCH → GROW → COALESCE → ROLL OFF → to mouth**. Droplets show the whole progression: tiny beads, growing drops, a large merging drop, then an elongated drop rolling down the slope. |
| **c · From surface to harvester** | Device | A conceptual translation of the rule: a plate patterned with alternating wettable (coral) and non-wettable (petrol) stripes. Fog arrives as fine droplets; drops grow and merge on the plate; gravity carries them to a funnel and a vial of clean water. Three steps — **Pattern · Coalesce · Collect** — name the design logic. |

The narrative arc is deliberate: the eye travels from the poetic scale (mist over a dune), to the explanatory scale (one surface with two chemistries), to the applied scale (a device with no moving parts). Across all three, **coral = hydrophilic / attracting**, **petrol = hydrophobic / repellent**, and **cyan = water**. The same colour code returns in the legend, the drops on the plate and the water in the vial.

## Visual language

| Token | Choice |
|---|---|
| Canvas | 1800 × 1200, 3:2 landscape |
| Grid | Outer margin 80px. Left scene panel 930 × 820 with 24px radius. Right column 660px wide: panel b 660 × 416, 22px gutter, panel c 660 × 382. One header rule at y=248, one footer rule at y=1130. |
| Paper | `#F7F3EB` warm off-white; cards at `#FCFAF5`; no pure white glare. |
| Ink | `#10343E` deep petrol for title, badges, labels; secondary text `#36555D` / `#60797E`. |
| Fog / water | Teal `#14747C`; bright aqua `#4CCFD0`; pale aqua `#A8DAD3`–`#E6F2EC` in the fog gradients. |
| Warm accent | Coral `#E47A5B`; deep coral `#BC5B40` for typography. Used for the hydrophilic summits, roll-off cue, panel letters and small callouts. |
| Land | Warm sand gradation from `#F5DDA9` at the crest through `#D09B60` to `#9E6D47`; misty mid-dunes in desaturated ochre. |
| Typography | Arial Regular / Bold throughout: 95px title, 30px deck, 27.5px bold panel headings, 18.5–22px labels, 14–19px tracked micro-labels. Georgia Italic 31px for the genus name *Stenocara sp.* |
| Texture | None photographic. Fine grain is restricted to 148 seeded fog droplets, 115 quartz-like specks and deterministic gradient glows. |

The palette is intentionally narrow: two temperature families (teal water / warm sand) plus one coral accent. The coral has a job — it marks the wettable regions — rather than being scattered as decoration.

## Vector craft

Everything is authored in Python with **Skia** (`skia-python 144.1`) and rendered by the same `draw(canvas)` to SVG, PDF and PNG. No bitmap is placed into the artwork at any stage.

- **Fog** is three things stacked: a radial soft bloom, two long Bézier banks filled with horizontal transparent gradients, and three thin “watercolour” wisps. Seeded droplets add suspension. No blur filter is needed, so the SVG stays portable.
- **Dunes** are built from three open ridge paths closed to the ground. The foreground sand gradient, the faint terraced contour echoes (translated ridge paths clipped into the sand), a warm rim light and sparse quartz dots give depth and scale.
- **The beetle** is a natural-history side view made from cubic Bézier outlines: head capsule, pronotum, domed elytra, two antennae, three walking legs with joints and spines, and tiny cast shadow. Gradient fills, longitudinal striae, punctures and two rim lights (cool fog light above, warm sand bounce below) give the dark petrol body volume. Seven small coral domes on the back are the hydrophilic bumps; two vector water drops sit on them. Panel **b** is drawn as a magnifying ring with a coral letter chip.
- **The magnified surface** is a smooth sampled curve (four rounded cosine humps) closed into a deep-teal section. Coral caps are painted over the summits; water beads use radial gradients with a white specular oval and a second faint caustic dot. Droplet radii follow the mechanism right-to-left, with small arrows between stage names to make the direction unambiguous.
- **The harvester** is drawn in rotated local coordinates: a rounded plate with alternating rounded stripes clipped to the plate shape, a subtle thickness slab, growing droplets, then a funnel and glass vial with a curved water meniscus, graduation marks and bubbles. Every part is a `skia.Path`, geometric primitive or gradient.
- **Type becomes vector outlines.** SVG is exported with `kConvertTextToPaths_Flag`; there are zero `<text>` nodes and no font dependency when the file is opened elsewhere. The SVG also carries `viewBox="0 0 1800 1200"`.
- **Determinism.** Every scatter field uses a local `random.Random(seed)` created inside the draw call. The three backends are identical bit-for-bit across reruns.

## Files

| File | Purpose |
|---|---|
| [fog_harvester.py](fog_harvester.py) | Complete drawing source, CLI, English labels, design notes in comments |
| [out/drinking-the-fog.svg](out/drinking-the-fog.svg) | Primary vector deliverable: 1800×1200 viewBox, outlined text, no embedded raster |
| [out/drinking-the-fog.pdf](out/drinking-the-fog.pdf) | One-page vector PDF, 1800×1200 pt, 14 embedded Type0 fonts, zero raster XObjects |
| [out/drinking-the-fog.png](out/drinking-the-fog.png) | 1800×1200 raster preview only |
| [skia_kit.py](skia_kit.py) | Reusable Skia helper library (same as the skill's `scripts/skia_kit.py`) |
| [check_vector.py](check_vector.py) | Vector purity and file health checker (same as the skill's `scripts/check_vector.py`) |

## Reproduce

Tested with **Windows 11 · Python 3.13.3 · skia-python 144.1**. From this folder:

```powershell
python -m pip install skia-python==144.1
python fog_harvester.py --out out
python check_vector.py out
```

The drawing itself only needs `skia-python` and the Python standard library. `pymupdf` is optional and is used for the deeper PDF checks below.

Other options:

```powershell
python fog_harvester.py --only svg --out out
python fog_harvester.py --only png --scale 2 --out out_2x
python fog_harvester.py --basename fog-harvester --out out
```

**Fonts.** The figure uses Arial Regular/Bold and Georgia Italic from Windows system fonts; font files are not redistributed. On another platform, edit the `ARIAL`, `ARIAL_BOLD`, and `GEORGIA_ITALIC` candidate lists at the top of `fog_harvester.py` to installed equivalents. `skia_kit.find_font()` searches standard font directories and raises a clear error if nothing is found.

## Verification record

Run on 2026-12-21:

```text
3 files checked, 0 failed.

SVG  drinking-the-fog.svg  712,843 bytes
     1800 × 1200; viewBox="0 0 1800 1200"
     path×419, ellipse×605, rect×8
     linearGradient×37, radialGradient×54, clipPath×9
     <text>×0, <image>×0, data:image×0, foreignObject×0

PDF  drinking-the-fog.pdf  436,054 bytes
     1 page, 1800 × 1200 pt
     724 vector drawing operations
     embedded raster XObjects: 0
     font objects: 14 (all Type0 / TrueType, no Type3)
     extractable text: 823 characters

PNG  drinking-the-fog.png  429,407 bytes
     1800 × 1200, preview only
```

**Cross-renderer check.** The PNG was compared with an Edge headless render of the SVG and a PyMuPDF render of the PDF at the same size. All content, gradients and label positions matched by eye. Mean absolute pixel difference: **0.848 / 255** for SVG and **1.489 / 255** for PDF; pixels with any channel difference greater than 16 were about 1.25% and 1.41% respectively, concentrated on antialiased type edges and gradient banding. This is normal rasteriser variance, not missing artwork.

**Reproducibility.** A second complete export of the same source produced byte-identical SVG, PDF and PNG files:
SVG `2dc6253e2a38dfd5…`, PDF `f04dace1736939a2…`, PNG `0e85c50ec1fede3a…` (SHA-256 prefixes).

## Iteration log

1. **First render.** The three-scale arc and hierarchy worked immediately: warm sand and cool fog pull the eye to the beetle; coral caps key the mechanism. Two specific flaws were visible: the *Hydrophobic valley* leader ended on the slope next to a droplet rather than inside the trough, and the apparatus in panel c sat too close to the card's bottom edge.
2. **Second pass.** The valley leader was re-curved to land exactly at the trough between bumps 3 and 4. The apparatus was lifted 6px, and the right-column step captions were moved inward so “wettable stripes” and “grow, then merge” stay clear of the rounded border. The beetle's eye was narrowed and its bright highlight reduced so the animal reads as a field-guide illustration rather than a cartoon character.
3. **Orientation pass.** The beetle faces left in panel a, so the first version of panel b — with droplets catching on the left and rolling right “to mouth” — silently contradicted the anatomy. The entire droplet progression was reversed: small droplets now land on the rightmost summit, grow and merge on the middle humps, and roll off the leftmost flank towards the mouth on the left. Small arrows between the stage words make the right-to-left flow explicit. The hydrophilic leader was re-aimed at the clean right shoulder of the roll-off hump so it does not point into the big drop.
4. **Final inspection.** Full-frame and 680px crops of panels b and c were inspected; footer, title and right-hand labels were measured against the card edges. Then SVG, PDF and PNG were exported, checked for vector purity and cross-rendered as recorded above.

## Scientific scope and attribution

This is a **conceptual schematic, not a data figure**. It is not to scale, and its geometry is intentionally simplified. The sequence in panel b follows the classic wettability-contrast account described by Parker and Lawrence; it is not a universal consensus and the role of bumps, surface chemistry, body orientation, and species-specific behaviour has been discussed and revisited since. The genus label *Stenocara* sp. follows that classic account rather than claiming a definitive species identification. The collector in panel c is an imagined design translation, not an experimentally validated device, and the figure makes no quantitative performance claim.

Classic reference: Parker, A. R. & Lawrence, C. R. *Water capture by a desert beetle.* **Nature 414**, 33–34 (2001). DOI: [10.1038/35102108](https://doi.org/10.1038/35102108).

The artwork is original Python + Skia code written for this repository; the cited paper is credited as the source of the scientific motif, not as an endorsement of this illustration.
