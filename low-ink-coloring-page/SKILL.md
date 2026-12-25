---
name: low-ink-coloring-page
description: Transform raster line art and children's coloring pages into printer-economical sheets with thin gray contours and optional same-color hatching while preserving composition and color-by-number keys. Use when the user says “примени навык раскраски”, asks to save ink or toner, replace solid black fills with diagonal hatching, turn black contours gray, or prepare JPG/PNG line art for low-ink printing.
---

# Low-Ink Coloring Page

Version 1.2.0

Create a child-friendly coloring page that preserves the source while minimizing dark-ink coverage. Treat the user's source image as the edit target, not merely a style reference.

## Required result

- Preserve the canvas aspect ratio, crop, composition, subjects, poses, expressions, object placement, recognizable details, and existing text unless the user explicitly requests a change.
- Keep the background and most enclosed regions pure white.
- Make broad contours genuinely thinner, not merely lighter. Keep them clean, continuous, and easy to see when printed; aim for roughly 0.2–0.35 mm on the intended sheet. Preserve already fine lines, tiny digits, and readable labels; do not thicken them. Inspect actual-size detail after thinning.
- Remove solid fills, gradients, shadows, photorealistic texture, and dense cross-hatching. By default preserve existing colored regions and palette swatches as sparse hatching of the same color; never color originally white areas. Use all-grayscale only when requested or when the source has no color.
- Do not add characters, objects, decorations, text, borders, or watermarks.
- Simplify only genuinely noisy micro-detail that would print poorly.

## Convert dark fills

1. Replace large solid-black regions with single-direction parallel hatching near 45 degrees.
2. Space hatch lines generously: aim for a white gap about four to seven times the line width.
3. Clip hatching precisely to the original filled shape.
4. Preserve white highlights and holes; add a thin gray keyline only when needed to keep a highlight legible.
5. Convert small solid-black accents to hollow outlines when that preserves the expression; otherwise use sparse hatching.
6. Never use cross-hatching or introduce a new dark area.

## Preserve color in sparse hatching

- Replace fully colored areas, including palette keys and previously colored parts of a page, with single-direction parallel hatching of the original color. Keep gaps white and around four to seven times the stroke width.
- Preserve every palette swatch, number, label, color mapping, and position. Gray/brown/dark-blue colors must remain distinguishable; do not turn all swatches gray. Do not infer or repair an ambiguous source label without asking.
- Preserve overprinted digits, symbols, and white highlights. Where white-on-dark digits would disappear after removing a fill, keep the same digit shape as a thin gray mark with a clear white halo.
- Gray only neutral outlines and neutral dark fills. Preserve intentional colored hatching, including low-saturation hues.

## Use gray ink for neutral marks

Never leave true black in the final page.

- Use neutral gray `#888888` (RGB 136) as the default darkest contour and hatch tone.
- Permit `#808080` for unusually thin, degraded, or low-resolution source lines that need extra print reliability.
- Permit up to `#969696` for thick, clean source lines when maximum ink economy is more important.
- Keep antialiased edge pixels lighter than the core line and keep the background `#FFFFFF`.
- Do not emulate this rule by globally raising brightness or exposure. Global exposure can erase weak details and alter the page. Apply a controlled grayscale floor only to ink pixels.
- After converting to grayscale, use the default tone mapping `L_out = max(L_in, 136)`, then map near-white background pixels to 255.

Prefer PNG. When the bundled Python tools are available and permitted, run the matching command on the structurally edited PNG from the skill folder.

For intentional colored hatching, use this command on a clean edit with neutral gray outlines and no unwanted color cast. The zero threshold retains even subtle differences between RGB channels.

```bash
python3 scripts/gray_line_art.py EDITED.png OUTPUT.png \
  --preserve-color --chroma-threshold 0 --ink-gray 136 --white-threshold 248
```

For a grayscale-only page, use this command.

```bash
python3 scripts/gray_line_art.py EDITED.png OUTPUT.png \
  --ink-gray 136 --white-threshold 248
```

## Workflow

1. Inspect the source at full resolution and identify every filled-dark region, white highlight, colored mark, gray fill, and piece of existing text.
2. Use the available image editor to thin wide contours and replace dark and colored fills with sparse hatching. Keep neutral strokes gray, white regions white, and the original shapes, positions, tiny digits, labels, and highlights intact. Include these requirements in the edit prompt.
3. If permitted, use the optional `scripts/thin_color_hatch.py` helper (Pillow, NumPy, SciPy) for source-aligned thinning and hatching. Pass a JSON configuration with `--config`. Use original-image rectangles `[x0, y0, x1, y1]` where needed. Use `fill_boxes` for dark fills, `reverse_boxes` for white-on-dark digits, `protect_boxes` for tiny text, and tightly cropped `color_boxes` for intentional pale, muted, or dark colors the automatic mask misses. Inspect shapes to keep wide lettering and line intersections intact.
4. Apply the matching color or grayscale command above. If the scripts are unavailable, check the page against the same criteria using the available tools.
5. Inspect the final page at full resolution.
6. Verify all conditions below before delivering it.

## Validation

- Confirm that the output dimensions and aspect ratio match the intended source.
- Confirm that neutral ink is no darker than the selected ink-gray value. Original colored hatching may legitimately have darker channels.
- Confirm that neutral strokes are grayscale and that only intended original colored regions retain colored hatch pixels. For all-grayscale requests, require no chromatic pixels.
- For colored pages, compare every swatch and its number with the source after the final pass. If a pale or muted swatch lost its hue, restore its sparse hatching at the edited stage and recheck the finished palette.
- Confirm that the background is white and no solid-black fill remains.
- Confirm that hatching is one-directional, sparse, clipped, and does not cover highlights.
- Confirm that text is unchanged and readable.
- Confirm that no subject, limb, feature, border, or composition element disappeared or moved.

When discussing printing, recommend **Draft/Eco** when available. Recommend **Grayscale/Black ink only** only for all-grayscale output; to retain colored palette hints, use color printing. Do not promise exact cartridge savings: printer drivers may dither gray or use composite CMY black differently.
