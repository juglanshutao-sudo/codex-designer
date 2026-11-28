# Gold Template 03 — High-Key Alabaster HUD

Inspired by visually verified benchmark `173-synth-mode`. Ideal for futuristic fashion, AI creative instruments, robotics, and precision software explicitly rejecting dark cyberpunk tropes.

## Palette & Tokens

- `--bg`: `#ffffff` (pure high-key white with faint 1px architectural grid `#f1f5f9` / `rgba(0,0,0,0.04)`)
- `--ink`: `#000000` (primary), `#64748b` (technical micro-labels)
- Selection state: `selection:bg-black selection:text-white`

## Typography

- **Display**: `Orbitron` (`700/800/900`) or wide geometric display for brand mark and left-aligned stacked H1 (`clamp(2.15rem, 4.5vw + 0.75rem, 5.25rem)`).
- **Body & Controls**: `Plus Jakarta Sans` (`400/500/600/700`), fluid `clamp()` sizing throughout (`--pad-x: clamp(1.25rem, 4.5vw, 5rem)`).

## Layering & Motion

- Closed stack: high-key centered subject visual/portrait (`z-0`, white/silver tones harmonizing with `#ffffff` canvas) -> asymmetric left headline block + bottom-right micro emblem block (`relative z-10`) -> `z-50` slide-over drawer.
- Framing details: ultra-thin `1px solid #000` corner view-finder brackets `[ ]` framing only the primary headline block and the bottom-right telemetry glyph; hairline `1px` outlined primary button (`Action ->`)—no filled neon blocks.

## Explicit Prohibitions

- Explicitly forbid purple/cyan gradients, dark neon glow, cream warm tints, decorative cards, or unsolicited drop shadows.

## Copyable Spec Prompt Skeleton

```text
Build a high-key pure-white futuristic interface for <BRAND_NAME> (<PRODUCT_DOMAIN>).
Visual system: `#ffffff` background, `#000000` ink, `#64748b` secondary technical labels, ultra-faint drafting grid lines, and crisp `1px` corner viewfinder brackets framing the left headline block and bottom-right micro-emblem.
Typography: wide geometric display font (`Orbitron` or geometric display) for stacked uppercase H1, paired with `Plus Jakarta Sans` using continuous fluid `clamp()` scaling for nav and outlined CTA (`Action ↗`).
Focal composition: high-key alabaster/silver centerpiece visual (`z-0`) leaving clear asymmetric left whitespace for headline (`relative z-10`).
Constraints: NO dark mode, NO purple/neon glow, NO cream tones, NO rounded card boxes, NO prose paragraphs.
```
