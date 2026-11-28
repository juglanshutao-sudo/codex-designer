# Gold Template 04 — Kinetic Magazine Stagger

Inspired by visually verified benchmark `015-securify-hero`. Ideal for cybersecurity, fintech, developer infrastructure, and SaaS products breaking away from padlocks, shields, and 3D globes.

## Palette & Tokens

- `--bg`: `#000000`
- `--ink`: `#ffffff`
- `--nav-pill`: `rgba(23,23,23,0.9)` with `backdrop-filter: blur(12px)`
- `--accent-pill-bg`: `#ffffff`, `--accent-pill-ink`: `#0a0a0a`

## Typography

- **Display & UI**: `Readex Pro` (`300–700`) or bold tight geometric sans; hero word clusters use `.hero-title { letter-spacing: -0.04em; line-height: 0.95; }` at monumental scale (`clamp(4rem, 11vw, 9.5rem)`).
- **Callouts**: Crisp `14px` stat values (`+65k`, `+1.5b`) with `11px` muted labels connected by `1px` diagonal hairline pointers.

## Layering & Motion

- Closed stack: dynamic full-bleed action/editorial photography (`z-0`) -> top floating 3-zone pill nav (`z-20`: brand pill left, 4-link nav pill center, solid white CTA pill right) + asymmetric 3-word display typography staggered diagonally around the moving subject (`relative z-10`).
- Contrast check: position giant white display words across dark pockets around the subject so legibility stays crisp without adding heavy full-screen scrims.

## Explicit Prohibitions

- Zero 3D padlocks/shields/wireframe globes, zero purple cyber clouds, zero centered H1+subtitle+2-CTA stack, zero 3-card feature rows below the fold.

## Copyable Spec Prompt Skeleton

```text
Build a kinetic magazine-style hero for <BRAND_NAME> (<PRODUCT_DOMAIN>).
Visual system: `#000000` canvas with an unexpected, high-motion editorial photograph (avoid literal domain clichés like padlocks or globes) filling `z-0`.
Navbar (`z-20`): three-part floating bar—left brand mark pill, centered 4-link dark frosted pill (`bg-neutral-900/90 backdrop-blur`), right solid white `#ffffff` primary CTA pill.
Typography & composition (`relative z-10`): break the 3-word core statement into huge staggered display words (`Readex Pro`, `letter-spacing: -0.04em`, `line-height: 0.95`) placed asymmetrically around the subject, anchored by one concise 2-line left caption and 2–3 corner diagonal hairline metric callouts.
Constraints: NO purple gradients, NO literal security/SaaS clichés, NO centered hero stack, NO rounded bento cards.
```
