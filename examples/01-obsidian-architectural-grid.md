# Gold Template 01 — Obsidian Architectural Grid

A visual starting point for creative studios, hardware tools, engineering labs, and structural interfaces. Adapt it to the project's actual interaction.

## Palette & Tokens

- `--bg`: `#0d0905` / `#130e09` (warm obsidian—avoid generic `#0f172a` slate or violet gradients)
- `--ink`: `#ffffff` (primary display), `rgba(255,255,255,0.72)` (secondary metadata)
- `--grid`: `rgba(255,255,255,0.0265)` (subtle 12-column vertical hairlines)
- `--rule`: `rgba(255,255,255,0.115)` (one continuous horizontal datum rule across viewport)
- `--pill-bg`: `#fcfcfc`, `--pill-ink`: `#141414`

## Typography

- **Display & Body**: Neo-grotesque sans (`Archivo` / `Inter` / Helvetica lineage) with:
  `-webkit-font-smoothing: antialiased; text-rendering: geometricPrecision; font-kerning: normal;`
- **Scale**: Use uniform proportional scaling `--u: min(100vw / 1280, 100dvh / 800)` or tight `clamp()`; hero display uppercase with tight tracking (`-0.03em`) and compressed leading (`0.92`).
- **Metadata**: Crisp `11px–12px` micro-copy aligned cleanly to vertical grid rails.

## Layering & Motion

- Closed stack: `z-0` backlit visual/media -> `relative z-10` hairline grid + 3-tier layout (micro header, horizontal datum row, monumental bottom-anchored display) -> `z-50` drawer.
- `:focus-visible`: `1px solid #ffffff; outline-offset: 3px;`.
- Motion: restrained `transform`/`opacity` reveal with `cubic-bezier(0.22, 1, 0.36, 1)`; keep the main view quiet once settled and support reduced motion.

## Explicit Prohibitions

- Zero card boxes, zero neon/purple ambient glows, zero rounded bento grids, zero explanatory marketing paragraphs beneath the display headline.

## Copyable Spec Prompt Skeleton

```text
Build a single full-viewport hero for <BRAND_NAME> (<PRODUCT_DOMAIN>).
Visual system: warm obsidian background (#0d0905 -> #130e09), faint vertical hairline grid (rgba(255,255,255,0.0265)), and one continuous mid-viewport horizontal rule (rgba(255,255,255,0.115)) carrying 3 concise discipline labels.
Typography: neo-grotesque display with geometricPrecision rendering; monumental tight-tracked uppercase display headline (3 lines max) anchored at bottom above minimal footer metadata, plus crisp 11px top studio coordinates and high-contrast #fcfcfc/#141414 Menu trigger.
Focal visual: generate or stage one backlit focal subject in the center z-0 layer with warm rim contrast; wrap foreground UI in relative z-10.
Constraints: NO card containers, NO purple/blue gradients, NO ambient glow washes, NO explanatory prose paragraphs, NO dummy filler text or generic placeholder brand names.
```
