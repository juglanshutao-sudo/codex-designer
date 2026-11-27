# Design Modes & Prompt Discipline

`codex-designer` preserves the six specialized design disciplines from `oil-oil/grok-designer` and maps them onto the Antigravity + Codex Desktop workflow (zero external APIs).

## 1. The Six Commands

| Command | Role | Required Inputs | Output / Format |
| :--- | :--- | :--- | :--- |
| `ui` | Visual & UI critique | Target UI files + screenshots (`-i`) + design tokens (`-f`) | Markdown review (`-o <name>.md`) |
| `ux` | UX & task-flow critique | Component logic, hooks/routes, validation + sequential screenshots | Markdown review (`-o <name>.md`) |
| `ui,ux` | Parallel independent UI + UX review | Both UI & state/flow files | Two independent outputs (`*-ui.md`, `*-ux.md`), synthesized with UX first |
| `direction` | Art direction & design imagery | Product brief / reference page / moodboard | Design imagery Markdown (`-o <name>.md`) |
| `html` | Standalone HTML design draft / candidate sheet | Optional brief, brand tokens, reference mockup | Complete raw HTML (`<!doctype html>...</html>`), validated via `validate html` |
| `svg` | Clean SVG icon, illustration, or handwritten wordmark | Optional brand doc / reference | XML-valid `<svg>...</svg>`, validated via `validate svg` |

## 2. Hard Design Rules (Anti-AI-Cliché)

1. **No premature code critique in `ui` / `ux` reviews**: Keep design review strictly focused on what users perceive and operate (hierarchy, rhythm, typography, color, state feedback, task model, recoverability), never CSS lint or engineering debt.
2. **Reuse before invention**: Always instruct Codex Desktop to reuse existing components, selectors, tokens, classes, and layout patterns visible in the codebase.
3. **Preserve stability ("Do not change")**: Every `ui` / `ux` review ends with concrete elements/tokens/flows that must stay untouched.
4. **Recognizable subject & restrained memory point (`direction` / `html`)**:
   - Avoid default AI templates (generic tech, neon, cyberpunk, SaaS-card grid clichés) unless explicitly requested.
   - Spend strong visual treatment (motion, inline SVG, tactility) on **one key action, brand memory, or primary content entry point**; keep surrounding lists, forms, and explanations quiet and scannable.
   - Use realistic domain content—never `lorem ipsum`.
5. **Paper-and-ink SVG wordmarks (`svg`)**:
   - Default handwritten wordmarks to hand-shaped paths with pen-pressure/ink tactility and subtle writing animation, not glowing/metallic/neon effects.
   - Escape bare `&` as `&amp;` so XML parses cleanly.
6. **Do not pre-design when requesting independent options**:
   - When generating multiple candidates or dispatching an alternate draft to Codex Desktop, label them neutrally ("方案 1 / 方案 2") without imposing agent-invented theme names unless the user asked for them.

## 3. Synthesizing `ui` + `ux`

When running combined `ui,ux` review:
1. Present **UX** findings first (task model, control choice such as inline chip editor vs split add/delete inputs, state feedback, friction, recoverability).
2. Present **UI** findings second (hierarchy, typography, spacing, contrast, polish).
3. If UX and UI recommendations conflict, **UX structural decisions take precedence**; explicitly mark which UI tweaks only apply if the affected element remains.
