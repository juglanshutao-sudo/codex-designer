---
name: codex-designer
description: >-
  Antigravity + Codex Desktop cross-model UI/UX design director and review
  orchestrator (zero external APIs). Use when the user asks for UI/UX design
  review (`ui`, `ux`, `ui,ux`, `critique`), Double Diamond exploration (`diverge`,
  `direction`), standalone HTML/SVG drafts (`html`, `svg`), visual de-cliché /
  subtraction polish, or commanding Codex Desktop to implement and visually
  verify UI/UX changes via `codex queue --resume`.
---

# Codex Designer — Antigravity Design Director + Codex Desktop Orchestrator

This skill adapts `oil-oil/grok-designer` (originally Gemini Designer) and its Double Diamond + Fresh-Context Critique methodology into a **zero-API cross-model workflow**:

- **Antigravity (Design Director & Orchestrator)** drives Double Diamond divergence (`diverge`, `direction`), standalone `html`/`svg` drafts, bespoke imagery (`image-generator`), `browser` live rendering & screenshots, and empty-context blind `critique` scoring (`>= 9/10` pass bar).
- **Codex Desktop (`codex.exe queue --thread <THREAD_ID> --resume`)** executes project source changes, shaders/craft polish, subtraction cleanup, and local tests via `.codex-tasks/` orders—using your local Codex Desktop session with **no ZenMux/Grok API keys**.
- Compatible with `codex-orchestrator` rules (baseline protection, strict allowlists, no `git commit`, max 2 rework rounds).

Read [references/prompts.md](./references/prompts.md) for the 8 design commands plus the **Negative Checklist (AI Default Traps)**, **Positive Checklist (Human Designer Moves)**, and **Neutral Intentional-Use Rule**, [references/craft-patterns.md](./references/craft-patterns.md) for studio typography/motion archetypes and 7 real visual/CSS QA traps (`@layer base`, closed `z-index`, contrast, clipping bounds), [references/design-methodology.md](./references/design-methodology.md) for the Double Diamond playbook, and [references/codex-handoff.md](./references/codex-handoff.md) for the Codex Desktop handoff, 3-step visual audit rule, blind-subagent critique loop, and rework protocol. When drafting a spec or HTML mockup in a specific visual archetype, read only the matching template under [examples/README.md](./examples/README.md) on demand.

## Helper CLI (`scripts/codex_designer.py`)

Run with Python 3.11+ from the skill's `scripts/` directory:

- `python "<skill_dir>/scripts/codex_designer.py" doctor` — Verify dynamic `codex.exe`, `state_5.sqlite`, Python, and git.
- `python "<skill_dir>/scripts/codex_designer.py" threads --cwd "<project_root>"` — Find active Codex Desktop thread IDs bound strictly to `<project_root>`.
- `python "<skill_dir>/scripts/codex_designer.py" baseline --project "<project_root>"` — Save `.codex-tasks/000-baseline-git-status.txt` and `diff-stat.txt`.
- `python "<skill_dir>/scripts/codex_designer.py" prepare <diverge|direction|ui|ux|ui,ux|critique|html|svg> "<goal>" [-f file...] [-i img...] [--seed auto] -o <out.md>` — Bundle context, optional hidden inspiration seed, and mode criteria into `.codex-designer/`.
- `python "<skill_dir>/scripts/codex_designer.py" validate <html|svg> <artifact_path> [--fix-amp]` — Run strict structural checks on generated HTML/SVG before browser verification.
- `python "<skill_dir>/scripts/codex_designer.py" dispatch <implement|diverge|direction|ui|ux|ui,ux|critique|html|svg> "<goal>" --project "<project_root>" [--thread ID] [-f ...] [-i ...] [--allow ...] [--verify ...] [--round 1|2|3] [--dry-run]` — Write `.codex-tasks/<NNN>-<slug>.md` and queue it to local Codex Desktop via `codex.exe queue --resume`.

## Core Workflow (Double Diamond + Blind Critique)

1. **Diverge (Greenfield / Redesign)**:
   - When creating a new page or escaping generic AI templates, run `diverge` (optionally `--seed auto`) to produce **4 genuinely different directions** (distinct typography, palette, layout geometry, asymmetric negative space, and metaphor)—never rely on vague words like "unique" or "random".
2. **Focus & Draft**:
   - Let the user pick the strongest direction, optionally refine visual intent (`direction`), then build a standalone `html` or `svg` concept (`validate` + inspect live via `browser`). Present findings/mockups for confirmation before editing project code unless implementation was already authorized.
3. **Implement & Elevate Craft via Codex Desktop** (never edit business source directly when orchestrating Codex):
   - Bind `<THREAD_ID>` via `threads --cwd` and dispatch via `dispatch implement ...` with exact UI/UX specs, reuse-existing-tokens reminder, and "Do not change" preservation items.
   - During polish, actively break pure "code feel" where it adds focal value: generate bespoke assets/transparent overlays with `image-generator` or specify lightweight shaders (dot grid, ripples, cursor glow) on one primary focal point.
4. **Fresh-Context Blind Critique Loop (`critique`, >= 9/10 Gate)**:
   - Open the live app with the `browser` subagent, wait for entrance stagger/clip animations to settle, test key flows, verify computed spacing/layer visibility (`z-0` / `z-10` / `@layer base`), and capture screenshots.
   - For unbiased review, invoke a **fresh `invoke_subagent` with ONLY the screenshot(s) and user goal** (no code or conversation history) using the `critique` rubric: compare against a top design studio, penalize AI clichés, check production visual QA traps (`Screenshot -> Design Spec -> Source`), score `X/10`, and produce bold, concrete fixes.
   - If `< 9/10`, also pair with `ui,ux` checks (UX structural choices take priority over UI polish) and dispatch `--round 2` to Codex Desktop (max 2 auto-rework rounds).
5. **Final Subtraction & Human Copy Handoff**:
   - Before concluding, run a subtraction check: strip unnecessary explanatory prose, gradients, glows, and wrapper containers; keep text only for opaque icons or hover tooltips.
   - Present final user-facing headlines/taglines cleanly for the user to approve or hand-write.
