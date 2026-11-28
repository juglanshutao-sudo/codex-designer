"""Offline unit tests for codex-designer (zero external API calls)."""

from __future__ import annotations

import pathlib
import sqlite3
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import codex_designer as cd  # noqa: E402


def make_minimal_png(width: int, height: int) -> bytes:
    """Create minimal PNG header bytes containing IHDR dimensions."""
    ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + ihdr_data + b"\x00\x00\x00\x00"


def make_test_sqlite(db_path: pathlib.Path, rows: list[tuple]) -> None:
    """Create a minimal Codex state_5.sqlite threads table for testing."""
    con = sqlite3.connect(db_path)
    con.execute(
        """
        CREATE TABLE threads (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            name TEXT,
            cwd TEXT NOT NULL,
            model TEXT,
            updated_at INTEGER NOT NULL,
            archived INTEGER NOT NULL DEFAULT 0,
            sandbox_policy TEXT NOT NULL DEFAULT 'workspace-write',
            approval_mode TEXT NOT NULL DEFAULT 'on-request'
        )
        """
    )
    con.executemany(
        "INSERT INTO threads (id, title, name, cwd, model, updated_at, archived) VALUES (?, ?, ?, ?, ?, ?, ?)",
        rows,
    )
    con.commit()
    con.close()


class CommandAndContextTests(unittest.TestCase):
    def test_parse_command_list_supports_combo_and_rejects_mixed_asset(self) -> None:
        self.assertEqual(cd.parse_command_list("ui, ux"), ["ui", "ux"])
        self.assertEqual(cd.parse_command_list("ui+ux+ui"), ["ui", "ux"])
        with self.assertRaises(SystemExit):
            cd.parse_command_list("ui,html")
        with self.assertRaises(SystemExit):
            cd.parse_command_list("unknown")

    def test_prepare_multi_command_writes_utf8_suffixed_packets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            src = root / "TagEditor.tsx"
            src.write_text("export function TagEditor() { return <div>标签</div>; }\n", encoding="utf-8")
            img = root / "shot.png"
            img.write_bytes(make_minimal_png(1440, 900))

            rc = cd.main(
                [
                    "prepare",
                    "ui,ux",
                    "评审标签编辑器的视觉层次与交互摩擦",
                    "-f",
                    str(src),
                    "-i",
                    str(img),
                    "--project",
                    str(root),
                    "-o",
                    "tag-review.md",
                ]
            )
            self.assertEqual(rc, 0)
            ui_out = root / ".codex-designer" / "tag-review-ui.md"
            ux_out = root / ".codex-designer" / "tag-review-ux.md"
            self.assertTrue(ui_out.is_file())
            self.assertTrue(ux_out.is_file())
            ui_text = ui_out.read_text(encoding="utf-8")
            ux_text = ux_out.read_text(encoding="utf-8")
            self.assertIn("1440x900", ui_text)
            self.assertIn("标签", ui_text)
            self.assertIn("visual and UI designer", ui_text)
            self.assertIn("UX and interaction designer", ux_text)

    def test_prepare_html_default_extension_is_md(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            rc = cd.main(["prepare", "html", "生成一个产品主页概念稿", "--project", str(root)])
            self.assertEqual(rc, 0)
            files = list((root / ".codex-designer").glob("*-html.md"))
            self.assertEqual(len(files), 1)
            html_packet = files[0].read_text(encoding="utf-8")
            self.assertIn("@layer base", html_packet)
            self.assertIn("cubic-bezier(0.22, 1, 0.36, 1)", html_packet)
            self.assertIn("--radius: 0", html_packet)
            self.assertIn("Logoipsum", html_packet)

    def test_prepare_diverge_with_auto_seed_and_critique_blind_review(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            shot = root / "live.png"
            shot.write_bytes(make_minimal_png(1280, 800))

            rc_div = cd.main(
                [
                    "prepare",
                    "diverge",
                    "探索 4 个完全不同风格的效率首页",
                    "--seed",
                    "auto",
                    "--project",
                    str(root),
                    "-o",
                    "hero-diverge.md",
                ]
            )
            self.assertEqual(rc_div, 0)
            div_text = (root / ".codex-designer" / "hero-diverge.md").read_text(encoding="utf-8")
            self.assertIn("Hidden Inspiration Seed", div_text)
            self.assertIn("4 dramatically different", div_text)
            self.assertIn("Negative Checklist", div_text)
            self.assertIn("Positive Checklist", div_text)
            self.assertIn("Neutral Techniques", div_text)

            with self.assertRaises(SystemExit):
                cd.main(["prepare", "critique", "盲审当前截图", "--project", str(root)])

            rc_crit = cd.main(
                [
                    "prepare",
                    "critique",
                    "按顶级工作室标准盲审首页截图",
                    "-i",
                    str(shot),
                    "--project",
                    str(root),
                    "-o",
                    "hero-critique.md",
                ]
            )
            self.assertEqual(rc_crit, 0)
            crit_text = (root / ".codex-designer" / "hero-critique.md").read_text(encoding="utf-8")
            self.assertIn("1280x800", crit_text)
            self.assertIn("9/10", crit_text)
            self.assertIn("Prose everywhere", crit_text)
            self.assertIn("Dark mode is NOT inherently flawed", crit_text)
            self.assertIn("Studio Craft Archetypes", crit_text)
            self.assertIn("relative z-10", crit_text)


class ValidationTests(unittest.TestCase):
    def test_validate_html_accepts_complete_and_rejects_bad_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            good = root / "good.html"
            good.write_text(
                "<!doctype html><html><head><title>Test</title></head><body><h1>Real Copy</h1></body></html>",
                encoding="utf-8",
            )
            self.assertEqual(cd.main(["validate", "html", str(good)]), 0)

            lorem = root / "lorem.html"
            lorem.write_text(
                "<!doctype html><html><head></head><body>Lorem ipsum dolor sit amet</body></html>",
                encoding="utf-8",
            )
            with self.assertRaises(SystemExit):
                cd.main(["validate", "html", str(lorem)])

            fenced = root / "fenced.html"
            fenced.write_text(
                "<!doctype html><html><head></head><body><pre>```</pre></body></html>",
                encoding="utf-8",
            )
            with self.assertRaises(SystemExit):
                cd.main(["validate", "html", str(fenced)])

            file_url = root / "fileurl.html"
            file_url.write_text(
                "<!doctype html><html><head></head><body><img src='file:///c:/a.png'></body></html>",
                encoding="utf-8",
            )
            with self.assertRaises(SystemExit):
                cd.main(["validate", "html", str(file_url)])

    def test_validate_svg_and_fix_amp(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            svg = pathlib.Path(tmp) / "mark.svg"
            svg.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 40"><text>A & B</text></svg>',
                encoding="utf-8",
            )
            with self.assertRaises(SystemExit):
                cd.main(["validate", "svg", str(svg)])

            rc = cd.main(["validate", "svg", str(svg), "--fix-amp"])
            self.assertEqual(rc, 0)
            self.assertIn("A &amp; B", svg.read_text(encoding="utf-8"))


class CodexThreadAndDispatchTests(unittest.TestCase):
    def test_resolve_project_thread_strict_cwd_and_archived_filter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            codex_home = pathlib.Path(tmp) / "codex_home"
            codex_home.mkdir()
            project = pathlib.Path(tmp) / "MyApp"
            project.mkdir()
            other = pathlib.Path(tmp) / "OtherApp"
            other.mkdir()

            make_test_sqlite(
                codex_home / "state_5.sqlite",
                [
                    ("t-archived", "Old", None, str(project), "gpt-5", 100, 1),
                    ("t-empty", "EmptyCwd", None, "", "gpt-5", 200, 0),
                    ("t-other", "Other", None, str(other), "gpt-5", 300, 0),
                    ("t-active", "ActiveMyApp", "MyApp Thread", str(project).lower(), "gpt-5", 400, 0),
                ],
            )

            resolved = cd.resolve_project_thread(project, codex_home=codex_home)
            self.assertEqual(resolved["id"], "t-active")

            with self.assertRaises(SystemExit):
                cd.resolve_project_thread(project, explicit_thread="t-other", codex_home=codex_home)

            override = cd.resolve_project_thread(
                project,
                explicit_thread="t-other",
                allow_cwd_mismatch=True,
                codex_home=codex_home,
            )
            self.assertEqual(override["id"], "t-other")

    def test_baseline_preserves_existing_snapshot_and_dispatch_queues_codex(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            project = root / "demo_project"
            project.mkdir()
            codex_home = root / "codex_home"
            codex_home.mkdir()
            make_test_sqlite(
                codex_home / "state_5.sqlite",
                [("thread-123", "Demo UI", None, str(project), "gpt-5", 500, 0)],
            )

            status_file, _ = cd.ensure_git_baseline(project)
            status_file.write_text("M existing-uncommitted.tsx\n", encoding="utf-8")
            cd.ensure_git_baseline(project, force=False)
            self.assertEqual(status_file.read_text(encoding="utf-8"), "M existing-uncommitted.tsx\n")

            fake_codex = root / "codex.exe"
            fake_codex.write_text("stub", encoding="utf-8")
            recorded_calls: list[list[str]] = []

            def fake_queue(codex_exe: pathlib.Path, thread_id: str, message: str) -> subprocess.CompletedProcess[str]:
                recorded_calls.append([str(codex_exe), thread_id, message])
                return subprocess.CompletedProcess(args=[], returncode=0, stdout="queued", stderr="")

            with patch.object(cd, "DEFAULT_CODEX_HOME", codex_home), \
                 patch.object(cd, "find_codex_executable", return_value=fake_codex), \
                 patch.object(cd, "queue_codex_message", side_effect=fake_queue):
                rc = cd.main(
                    [
                        "dispatch",
                        "implement",
                        "优化首页首屏排版并复用 Button 组件",
                        "--project",
                        str(project),
                        "--name",
                        "hero-polish",
                        "--allow",
                        "src/Hero.tsx",
                        "--verify",
                        "npm run build",
                    ]
                )
            self.assertEqual(rc, 0)
            self.assertEqual(len(recorded_calls), 1)
            self.assertEqual(recorded_calls[0][1], "thread-123")
            task_file = project / ".codex-tasks" / "001-hero-polish.md"
            self.assertTrue(task_file.is_file())
            content = task_file.read_text(encoding="utf-8")
            self.assertIn("严禁执行 `git commit`", content)
            self.assertIn("001-hero-polish-report-r1.md", content)
            self.assertIn("@layer base", content)
            self.assertIn("relative z-10", content)
            self.assertIn("严禁未授权装饰", content)

            # Rework round 2 uses same task ID and produces -rework-r1.md / -report-r2.md
            rc_r2 = cd.main(
                [
                    "dispatch",
                    "implement",
                    "修复移动端按钮折行",
                    "--project",
                    str(project),
                    "--task-id",
                    "001",
                    "--name",
                    "hero-polish",
                    "--round",
                    "2",
                    "--dry-run",
                ]
            )
            self.assertEqual(rc_r2, 0)
            self.assertTrue((project / ".codex-tasks" / "001-hero-polish-rework-r1.md").is_file())

            # Round > 3 violates max 2 rework rounds
            with self.assertRaises(SystemExit):
                cd.main(
                    [
                        "dispatch",
                        "implement",
                        "第三轮返工应被拒绝",
                        "--project",
                        str(project),
                        "--round",
                        "4",
                        "--dry-run",
                    ]
                )


class ExamplesHygieneTests(unittest.TestCase):
    def test_gold_spec_templates_exist_and_have_no_hotlinks_or_placeholders(self) -> None:
        examples_dir = pathlib.Path(__file__).resolve().parents[1] / "examples"
        self.assertTrue((examples_dir / "README.md").is_file())
        templates = sorted(p for p in examples_dir.glob("0*.md"))
        self.assertEqual(len(templates), 5)
        for path in templates:
            text = path.read_text(encoding="utf-8")
            lowered = text.lower()
            self.assertIn("## Palette & Tokens", text, msg=path.name)
            self.assertIn("## Typography", text, msg=path.name)
            self.assertIn("## Explicit Prohibitions", text, msg=path.name)
            self.assertIn("## Copyable Spec Prompt Skeleton", text, msg=path.name)
            self.assertNotIn("cloudfront.net", lowered, msg=path.name)
            self.assertNotIn("higgs.ai", lowered, msg=path.name)
            self.assertNotIn("lorem ipsum", lowered, msg=path.name)
            self.assertNotIn("logoipsum", lowered, msg=path.name)


if __name__ == "__main__":
    unittest.main()
