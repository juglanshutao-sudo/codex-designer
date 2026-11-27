---
name: codex-designer
description: >-
  Antigravity + Codex Desktop cross-model UI/UX design director and review
  orchestrator (zero external APIs). Use when the user asks for UI/UX design
  review (`ui`, `ux`, `ui,ux`), art direction (`direction`), standalone HTML/SVG
  drafts (`html`, `svg`), visual de-cliché / polish, or commanding Codex Desktop
  to implement and visually verify UI/UX changes via `codex queue --resume`.
---

# Codex Designer — Antigravity Design Director + Codex Desktop Orchestrator

This skill adapts `oil-oil/grok-designer` into a **zero-API cross-model workflow**:

- **Antigravity (Design Director & Independent UI/UX Reviewer)** leads art direction, standalone HTML/SVG drafts, visual/interaction critique, `browser` subagent live rendering & screenshot verification, and acceptance gating.
- **Codex Desktop (`codex.exe queue --thread <THREAD_ID> --resume`)** executes project source changes, CSS/component implementation, and local tests via `.codex-tasks/` orders—using your local Codex Desktop session with **no ZenMux/Grok API keys or external billing**.
- Compatible with `codex-orchestrator` rules (baseline protection, strict allowlists, no `git commit`, max 2 rework rounds).

Read [references/prompts.md](./references/prompts.md) for the six design modes and anti-AI-cliché rules, and [references/codex-handoff.md](./references/codex-handoff.md) for the Codex Desktop handoff, browser verification, and rework protocol.

## Helper CLI (`scripts/codex_designer.py`)

Run with Python 3.11+ from the skill's `scripts/` directory:

- `python "<skill_dir>/scripts/codex_designer.py" doctor` — Verify local `codex.exe` (dynamically discovered from `OpenAI.Codex` Appx), `state_5.sqlite`, Python, and git.
- `python "<skill_dir>/scripts/codex_designer.py" threads --cwd "<project_root>"` — Find active Codex Desktop thread IDs bound strictly to `<project_root>`.
- `python "<skill_dir>/scripts/codex_designer.py" baseline --project "<project_root>"` — Save `.codex-tasks/000-baseline-git-status.txt` and `diff-stat.txt`.
- `python "<skill_dir>/scripts/codex_designer.py" prepare <ui|ux|ui,ux|direction|html|svg> "<goal>" [-f file...] [-i img...] -o <out.md>` — Bundle complete file context, image metadata, and built-in design criteria into `.codex-designer/` for structured review.
- `python "<skill_dir>/scripts/codex_designer.py" validate <html|svg> <artifact_path> [--fix-amp]` — Run strict integrity checks on generated HTML/SVG before visual review.
- `python "<skill_dir>/scripts/codex_designer.py" dispatch <implement|ui|ux|ui,ux|direction|html|svg> "<goal>" --project "<project_root>" [--thread ID] [-f ...] [-i ...] [--allow ...] [--verify ...] [--round 1|2|3] [--dry-run]` — Generate `.codex-tasks/<NNN>-<slug>.md` and queue it to local Codex Desktop via `codex.exe queue --resume`.

## Core Workflow

1. **Choose the right design mode**:
   - Visual hierarchy, typography, color, spacing, surfaces, finish -> `ui`
   - Task model, control choice, friction, validation, loading/error/empty/success states -> `ux`
   - Both visual and interaction review -> `ui,ux` (evaluate independently; present UX first, then UI; UX structural decisions override conflicting UI tweaks)
   - Art direction / design imagery Markdown before coding -> `direction`
   - Standalone concept page / multi-candidate comparison sheet -> `html`
   - Clean SVG icon, illustration, or paper-and-ink handwritten wordmark -> `svg`
2. **Collect full context before judging**:
   - Inspect complete relevant component, token/CSS, state/hook/route files, and capture or read live screenshots (`browser` subagent + `read_file`).
   - Do not guess missing state logic or review code/lint debt during `ui` / `ux` review.
3. **Confirm before touching project code**:
   - Present `direction`, `ui`/`ux` findings, or `html` mockups to the user for confirmation unless implementation was already explicitly authorized in this conversation.
   - Validate any generated `html` or `svg` with `validate` AND visually verify rendered appearance with the `browser` subagent before claiming visual readiness.
4. **Dispatch implementation to Codex Desktop** (never edit project business code directly when orchestrating Codex):
   - Verify `<THREAD_ID>` matches the project `cwd` via `threads --cwd`.
   - Write & queue the `.codex-tasks/` task order using `dispatch implement ...` (include exact UI/UX specs, reuse-existing-tokens reminder, "Do not change" list, allowlist, and verification commands).
   - Optionally use `dispatch html` / `dispatch direction` when the user wants Codex Desktop to produce an alternate draft for cross-model comparison.
5. **Cross-model visual acceptance & rework loop**:
   - After Codex finishes `report-r1.md`, verify `git status`/`diff` against baseline, re-run project tests, and launch the `browser` subagent to exercise interactive flows and capture screenshots.
   - Perform an independent `ui,ux` review of Codex's live result. If defects remain, dispatch `--round 2` (up to max 2 rework rounds) with concrete screenshot findings and pass conditions.
