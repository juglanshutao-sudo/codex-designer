# Gold Template 02 — Daylight Editorial Serif

Inspired by visually verified benchmark `187-vinyl`. Ideal for culture/music apps, editorial consumer products, artisan brands, and lifestyle flagships escaping dark-mode clichés.

## Palette & Tokens

- `--sky`: `#dbe6ee` (crisp daylight blue-gray gradient fading gently toward horizon)
- `--ink`: `#0b0b0c` (primary headline & CTA pill)
- `--ink-muted`: `#1e1e21` (nav links, `0.78` opacity on rest, `1.0` on hover)
- `--pill-bg`: `#0b0b0c`, `--pill-ink`: `#ffffff`

## Typography

- **Brand Wordmark**: Expressive character mark (e.g., `UnifrakturCook` blackletter or bespoke SVG handwritten wordmark) anchored top-left.
- **Hero Display**: `Instrument Serif` (regular + italic accent word), tall airy scale (`clamp(2.75rem, 5.2vw, 4.75rem)`), `line-height: 1.04`, `letter-spacing: -0.02em`.
- **Navigation & UI**: `Instrument Sans` or `Inter` (`14px`, weight `500`), generous breathing room.

## Layering & Motion

- Closed stack: full-bleed daylight photograph/generated focal object (`z-0`, positioned in lower half so upper sky stays uncluttered for typography) -> top bar + centered serif headline (`relative z-10`).
- Entrance: gentle `opacity` + `translateY(14px -> 0)` over `0.6s` with `cubic-bezier(0.22, 1, 0.36, 1)`.

## Explicit Prohibitions

- Zero dark translucent backdrop cards behind the headline, zero badge pills above H1, zero multi-column feature grids, zero glowing gradients.

## Copyable Spec Prompt Skeleton

```text
Build a single full-viewport daylight hero for <BRAND_NAME> (<PRODUCT_DOMAIN>).
Visual system: pale daylight canvas (#dbe6ee) opening cleanly over a tactile, sunlit focal object/scene positioned in the lower viewport (`z-0`), leaving generous unobstructed sky negative space in the upper half.
Typography: distinctive brand wordmark top-left (handwritten SVG or expressive display), centered 4-link airy nav (`Instrument Sans` 14px), one crisp solid `#0b0b0c` pill CTA top-right, and a centered two-line `Instrument Serif` headline (`#0b0b0c`, no backdrop box) carrying the product's core poetic truth in <= 10 words.
Constraints: NO dark scrim boxes behind text, NO eyebrow pill badges, NO explanatory subtitle paragraphs, NO emoji icons, NO generic dark-mode fallback.
```
