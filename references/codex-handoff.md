# Antigravity + Codex Desktop Handoff Protocol

This protocol integrates `codex-designer` with the user's `codex-orchestrator` rules so every design iteration runs locally through Antigravity and Codex Desktop without any external API or API key.

## 1. Strict Role Separation

| Phase | Owner | Responsibility |
| :--- | :--- | :--- |
| **Direction / Mockup / Spec** | **Antigravity** (Design Director) | Writes `direction`, `html`, or `svg` drafts (or runs `dispatch` if user wants a Codex alternate draft); checks HTML/SVG structure via `validate`; renders and inspects visually with the built-in `browser` subagent. |
| **User Gate** | **User** | Confirms direction, mockup, or structural UX changes before modifying project code (unless implementation was already explicitly authorized). |
| **Implementation** | **Codex Desktop** (`codex.exe queue --resume`) | Receives `.codex-tasks/<NNN>-<slug>.md`, modifies source/CSS/components, runs local builds/tests, writes `.codex-tasks/<NNN>-<slug>-report-r<k>.md`. |
| **Acceptance Review** | **Antigravity** (Independent UI/UX Reviewer) | Checks `git status` & `git diff` against baseline, re-runs tests, opens live app in `browser` subagent, inspects screenshots via `read_file`, conducts independent `ui,ux` acceptance review, and issues rework orders if needed. |

## 2. Ironclad Rules (Compatible with `codex-orchestrator`)

1. **Never edit business source code from Antigravity** when orchestrating a Codex project implementation—write `.codex-tasks/` orders and dispatch to Codex Desktop.
2. **Never run `git commit`, `git reset`, or `git checkout --`**, and forbid Codex Desktop from doing so in every task order.
3. **Preserve uncommitted baseline**: Always capture `.codex-tasks/000-baseline-git-status.txt` and `.codex-tasks/000-baseline-diff-stat.txt` before round 1 (`codex_designer.py baseline --project <dir>` or automatically via `dispatch`).
4. **Exact thread binding (`cwd` match)**:
   - Codex `workspace-write` sandbox permissions follow the thread's `cwd` in `~/.codex/state_5.sqlite`.
   - Always check `codex_designer.py threads --cwd "<project_root>"` and bind only to an active (`archived = 0`) thread whose normalized `cwd` equals the project root.
5. **Dynamic `codex.exe` discovery**:
   - Windows Store updates change the `OpenAI.Codex_<version>` path (e.g., from `26.1120.5083.0` to `26.1120.6357.0`).
   - Always locate `codex.exe` dynamically via `codex_designer.py doctor` / `dispatch` (uses `Get-AppxPackage OpenAI.Codex` and globbing), never hardcode a stale Appx version string.
6. **Only dispatch via `codex.exe queue --thread <ID> --message ... --resume`**:
   - Never use `codex exec`, `resume --last`, or external HTTP APIs.

## 3. Monitoring, Browser Verification & Rework Loop

1. **Wait cleanly after `dispatch`**:
   - `codex.exe queue` returning exit code `0` means the message is queued (`could not resume ... start a local daemon` is normal under Desktop stdio `app-server`). Do **not** blindly re-run `queue`.
   - Use `schedule` (3-5 minutes) to check for `report-r<k>.md`.
   - If stalled, inspect `~/.codex/sessions/YYYY/MM/DD/*<THREAD_ID>*.jsonl` read-only:
     - Growing `.jsonl` bytes/lines -> still working; keep waiting.
     - Prior `turn_aborted: interrupted` -> ask the user to click send in Codex Desktop UI to resume dequeuing.
2. **Built-in Browser Visual Verification (Replaces External Playwright Requirement)**:
   - After Codex Desktop completes implementation (or after Antigravity creates a standalone `html`/`svg` concept), invoke Antigravity's `browser` subagent to start/visit the local URL or file, click through key task flows (empty/loading/error/success states), and capture screenshots.
   - Read screenshots via `read_file` and run an independent `ui` + `ux` inspection against the confirmed design order.
   - If the project also includes Playwright or unit tests, re-run those checks from Antigravity directly—never claim unverified test results.
3. **Max 2 Rework Rounds**:
   - If UI/UX acceptance fails, issue `dispatch ... --task-id <NNN> --round 2` (generates `.codex-tasks/<NNN>-<slug>-rework-r1.md` and expects `-report-r2.md`) with concrete visual/interaction failures, screenshot evidence, and exact pass criteria.
   - Stop after 2 rework rounds (`round 3`) if still failing and report remaining issues transparently to the user.
