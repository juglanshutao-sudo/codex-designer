# Gold Template 05 — Tactile Paper Directory & Metric Cards

Distilled from visually verified benchmarks `121-macos-widget`, `114-intelligent-performance`, and `104-growth-decisions`. Ideal for desktop utilities, AI performance platforms, and B2B SaaS showcases needing clean structured scannability without generic SaaS bloat.

## Palette & Tokens

- Choose **one** sub-variant:
  - **Variant A (Paper Directory + Mist Wordmark)**: `#e6e6e3` / `#e3e3e0` warm paper top, `#0a0a0a` ink, `#6f6f6c` muted, `1px` subtle status pills, dissolving cleanly into a lower atmospheric scene with oversized frosted wordmark.
  - **Variant B (Paper-Gray + LED-Dot Grain Cards)**: `#f2f2f2` canvas, `#202020` ink, 3 rigid metric cards (`429×554` desktop ratio) using rich film-grain gradients (dusty rose / muted mauve / terracotta) unified by custom SVG dot-matrix numerals (`118 ms`, `24 M`, `16 K`) + white pill `Learn More`.
  - **Variant C (Radius-0 Swiss Contrast)**: `#ffffff` / `#0a0a0a`, `--radius: 0` sharp rectangular buttons (`#006cd2` cobalt accent) + muted/accent split headline (`primary #0a0a0a` + `muted #6b7378` + `accent #006cd2`).

## Typography

- `Inter` variable (`opsz 14..32`, weights `400–700`) with `font-optical-sizing: auto; -webkit-font-smoothing: antialiased; text-rendering: geometricPrecision;`.
- **Card Copy Ceiling**: Never put multi-sentence paragraphs inside feature cards—stick to `Metric Title` + `LED/SVG micro-viz` + `3-word caption` + `Action pill`.

## Contrast & Cascade Guardrails

- Wrap any global CSS reset inside `@layer base { ... }` so Tailwind spacing utilities never collapse to `0`.
- If dual-tone display headlines overlap a textured horizon or mountain ridge (Variant C), verify contrast across the ridge pixel-by-pixel (`>= 4.5:1` or adjust ridge lightness behind text).

## Explicit Prohibitions

- Zero multi-sentence card explanations, zero emoji icons, zero dark-mode purple glow washes, zero unlayered global CSS resets.

## Copyable Spec Prompt Skeleton

```text
Build a structured, tactile paper-ground showcase for <BRAND_NAME> (<PRODUCT_DOMAIN>).
Typography: `Inter` (`opsz 14..32`, `text-rendering: geometricPrecision`).
Layout (pick Variant A, B, or C):
- Variant A: Pale warm paper (`#e6e6e3`) 4-column editorial directory + `1px` hairline status pills on top, smoothly fading into a lower atmospheric visual (`z-0`) behind an oversized frosted display wordmark.
- Variant B: `#f2f2f2` stage with asymmetric top masthead (custom LED-dot keyword + right-aligned 3-line summary) above 3 equal tactile film-grain gradient cards containing custom SVG visualizations, dot-matrix numerals, <= 4-word captions, and crisp white CTA pills.
- Variant C: Sharp `--radius: 0` architectural UI chrome (`#006cd2` square buttons) + split-tone headline over textured landscape (`z-0`), verifying high contrast where colored text crosses mid-image ridges.
Constraints: wrap CSS resets in `@layer base`, NO multi-sentence card filler, NO emoji icons, NO dark-mode purple glow.
```
