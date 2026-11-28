# Studio Craft Patterns & Production QA Guardrails

Distilled from `motionsites-196-complete`—combining global telemetry across all 196 prompts, the 17-gate QA audit reports, AND direct visual inspection of 30 clean `PASS` desktop builds to isolate the top visually-verified benchmarks and reject silent failures.

## 1. Eight Visually-Verified Studio Archetypes (from Top MotionSites Builds)

Choose **one** cohesive archetype during `diverge` / `direction` / `html` instead of blending everything together:

1. **Obsidian Architectural Grid (`061-atelier-unit`, visual 9.5/10)**
   - **Palette & Grid**: Warm obsidian `#0d0905` / `#130e09`, faint vertical grid lines (`rgba(255,255,255,0.0265)`), single crisp horizontal hairline (`rgba(255,255,255,0.115)`), `#fcfcfc` inverse menu pill.
   - **Type & Craft**: Tight neo-grotesque display with `--u` uniform viewport scaling (`min(100vw / 1280, var(--vh) * 100 / 800)`), `text-rendering: geometricPrecision`, `font-kerning: normal`, crisp `1px solid` focus rings, backlit rim lighting—zero card boxes.
2. **Daylight Editorial & Blackletter/Serif Contrast (`187-vinyl`, visual 9.5/10)**
   - **Palette & Mood**: Sunlit sky-blue `#dbe6ee` and warm daylight staging with `#0b0b0c` ink—proving daylight airiness beats default dark gradients.
   - **Type**: Expressive blackletter wordmark (`UnifrakturCook`) paired with tall **Instrument Serif** headline and quiet **Instrument Sans** nav, keeping generous sky negative space.
3. **Monochrome Surreal Prop & Bare Comma Nav (`158-retro-futurist`, visual 9.5/10)**
   - **Layout & Nav**: Warm putty monochrome canvas, bare comma-separated nav (`Labs, Studio, Openings, Shop`), underlined CTA link, tactile physical prop portrait.
   - **Micro-Craft**: Intentional soft-blur lead-in line above crisp body copy and compact rounded pills (including a copy-email pill).
4. **Chamfered HUD & Architectural Monolith (`124-monolith-hero`, visual 9.0/10)**
   - **Geometry**: Midnight-slate focal object reflected in water; unified `45°` chamfered corners on the outer hairline frame, notched `ENTER`, `#f2e2dc` blush-stone `MENU`, and action CTA + vertical left chapter rail.
5. **High-Key Alabaster Fashion HUD (`173-synth-mode`, visual 9.0/10)**
   - **Anti-Cyberpunk Rule**: Pure `#ffffff` ground + `#000000` ink (`no purple, no cream, no cards-as-decoration, no glow effects`).
   - **Type & Framing**: **Orbitron** display + **Plus Jakarta Sans** body scaled continuously via `clamp()`, framed with hairline corner brackets `[ ]` and micro pixel glyph accents.
6. **Kinetic Magazine Framing (`015-securify-hero`, visual 9.0/10)**
   - **Anti-Cliché Staging**: Uses dynamic action photography (snowboarder on `#000` ground) instead of padlocks/shields for data security.
   - **Type & Callouts**: **Readex Pro** `.hero-title` (`letter-spacing: -0.04em; line-height: 0.95`) staggered asymmetrically around the subject + subtle diagonal hairline metric annotations (`+65k`, `+1.5b`).
7. **Paper Directory + Wordmark-in-Mist (`121-macos-widget`) & LED-Dot Grain Cards (`114-intelligent-performance`)**
   - **Directory + Atmosphere (`121`)**: Pale paper (`#e3e3e0`) 4-column directory and crisp `1px` status pills dissolving smoothly into a blue-hour landscape with oversized frosted wordmark behind mist (**Inter** `opsz 14..32`).
   - **Tactile Cards Done Right (`114`)**: Paper-gray canvas + custom LED-dot display wordmark echoing across 3 rigid (`429×554`) film-grain gradient cards (`118 ms` arc, `24 M` bar, `16 K` node lines) with ultra-terse 3-word captions.
8. **Sharp Radius-0 Swiss Chrome (`104-growth-decisions`) & Quiet-Pocket Editorial (`072-camper-overnight`)**
   - **Radius-0 Chrome (`104`)**: `--radius: 0` square buttons (`#006cd2` cobalt) and split-tone headline over analog film-grain landscape (always check contrast where colored headline text crosses busy mid-illustration ridges!).
   - **Quiet-Pocket Placement (`072`)**: **Gelasio** bold serif (`#fff`) + **Outfit** body anchored in the quiet dark mountain slope of a `#0b1a2b`/`#f15a3c` scene—no dark backdrop card needed.

## 2. Choreography & Layering Discipline

- **Signature Ease**: `cubic-bezier(0.22, 1, 0.36, 1)` — crisp launch with silky deceleration across stagger entrances (`fadeDown` nav `delay: i * 0.1s` paired with `fadeUp` metrics `delay: i * 0.12s`).
- **GPU-Only Animation Path**: Animate `transform` and `opacity` only; keep animations off layout/paint properties.
- **Closed Z-Index Stack**: Explicitly define layer ownership on full-bleed stages:
  `media/canvas (fixed/absolute inset-0 z-0)` -> `optional intentional scrim` -> `foreground content (relative z-10)` -> `drawer/modal (fixed z-50)`.
- **Zero Unsolicited Decorations**: Honor `pure black`, `no overlay`, and `do NOT` rules strictly—never invent ambient glows, gradient washes, or extra wrapper borders that were not designed.

## 3. Seven Real Visual/CSS QA Traps (Never Ship These)

1. **Tailwind v4 Unlayered Reset Collapsing All Spacing**:
   - Bare `*, *::before, *::after { margin: 0; padding: 0; }` beats `@layer utilities` and zeros out every `p-*` / `m-*` class.
   - **Fix**: Always wrap resets in `@layer base { ... }` and verify live `getComputedStyle(el).paddingLeft` in `browser`.
2. **Background Media Occluding Foreground (`z-index` Bug)**:
   - Positioned background `<video>` / `<canvas>` without `z-0` covers static foreground UI 100% while DOM `innerText` checks still report pass.
   - **Fix**: Always set `z-0` on background media and `relative z-10` on foreground sections, and verify visibly via screenshot.
3. **Animated Roll/Reveal Text Duplicating Lines**:
   - Text-roll wrappers missing explicit clipping height (`h-[20px] overflow-hidden`) render stacked duplicate labels and stretch pill heights.
4. **Wrapped Carets & Over-Stretched Flex Pills**:
   - Tight fixed widths push typewriter carets onto a second line; unconstrained flex CTAs stretch pills to full container width (`560px` instead of `210px`). Constrain CTA width (`w-fit` / `min-w-[...]`).
5. **Detached Offset Arrow Icons**:
   - Offset SVG icons copied without `position: absolute` inside a `relative` button render clipped at the top-left corner.
6. **Silent Contrast Failure on Bright Frames or Pale Grounds**:
   - White nav/CTA text over `#F2F1F0` or bright aerial media becomes invisible (`1.13:1`). Add `drop-shadow` over dynamic media or flip text polarity (`#1D3045` -> `#fff`) across bright-to-dark transitions. Distinguish deliberate low-emphasis hierarchy (`text-white/60`) from broken primary nav/CTA contrast.
7. **Broken Relative Paths, Fake Fonts, Placeholder Leaks & Missing Hero Media**:
   - Use `./` relative asset paths (never root `/...` which breaks under subpaths or `file://`).
   - Substitute unavailable commercial fonts with real SIL OFL fonts + source comment disclosure (never fake font files).
   - Keep primary external image URLs with clean `onError` initial/placeholder fallbacks so 403/404 URLs never spill broken alt text.
   - Watch for **missing hero centerpieces** (e.g. blank white/black voids where 3D/media assets failed to load) and **placeholder wordmarks** (`Logoipsum`) that slip past static regex checks (`lorem ipsum`)—only real screenshot review catches them!

## 4. Three-Step Visual Audit Rule (Avoid 49% False Positives)

When `critique` or `ui` inspects a live screenshot:
1. **Wait for entrance stagger / clip-path animations to settle** before judging elements missing or faint; distinguish video/media codec limits in headless sandboxes from real CSS defects.
2. **Cross-check three sources**: Screenshot + `getComputedStyle` / bounding-box -> Confirmed Design Spec & Prohibitions -> Source Code.
3. Never report an intentional spec rule (such as `text-white/60` secondary captions or deliberate edge overlap) as a bug—focus strictly on verified visual, hierarchy, contrast, or layout defects.
