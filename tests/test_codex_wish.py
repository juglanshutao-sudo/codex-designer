"""Offline CLI behavior tests for the native, packet-only wish workflow."""

from __future__ import annotations

import json
import os
import pathlib
import struct
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zlib


CLI = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "codex_wish.py"


def png_bytes(width: int, height: int) -> bytes:
    """Build a real, decodable RGB PNG using only the standard library."""
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    pixels = (b"\x00" + b"\x40\x80\xc0" * width) * height
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(pixels))
        + chunk(b"IEND", b"")
    )


class NativeWishCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.project = self.root / "project"
        self.project.mkdir()

    def run_cli(self, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(CLI), *args],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=15,
            check=False,
        )

    def prepare(self, mode: str, *extra: str) -> subprocess.CompletedProcess[str]:
        return self.run_cli(
            "prepare", mode, "做一个真正可用的轻量工具", "--project", str(self.project), *extra
        )

    def test_doctor_stays_ready_when_optional_git_and_node_are_missing(self) -> None:
        env = os.environ.copy()
        env["PATH"] = ""
        result = self.run_cli("doctor", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "ready")
        self.assertEqual(report["workflow"], "current-agent")
        self.assertTrue(report["tools"]["python"]["available"])
        self.assertFalse(report["tools"]["git"]["available"])
        self.assertFalse(report["tools"]["node"]["available"])
        self.assertEqual(report["external_requirements"], [])
        self.assertEqual(len(report["limitations"]), 2)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_each_mode_writes_only_the_explicit_packet_without_running_tools(self) -> None:
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        marker = self.root / "unexpected-tool-call"
        for name in ("git", "node", "codex", "codex.exe", "antigravity"):
            executable = bin_dir / name
            executable.write_text("#!/bin/sh\nprintf called > '" + str(marker) + "'\nexit 71\n", encoding="utf-8")
            executable.chmod(0o755)
        env = os.environ.copy()
        env["PATH"] = str(bin_dir)
        for mode in ("discover", "design", "critique", "delivery"):
            with self.subTest(mode=mode):
                target = self.project / "packets" / f"{mode}.md"
                result = self.run_cli(
                    "prepare", mode, "保留中文任务", "--project", str(self.project),
                    "-o", f"packets/{mode}.md", env=env,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["status"], "packet_written")
                self.assertEqual(report["mode"], mode)
                self.assertEqual(report["packet_path"], str(target))
                self.assertEqual(report["artifact_type"], "instruction_packet")
                self.assertEqual(report["execution_status"], "not_performed")
                self.assertIn("保留中文任务", target.read_text(encoding="utf-8"))
        self.assertFalse(marker.exists(), "Preparing instructions must not execute discovered tools")
        files = {str(path.relative_to(self.project)) for path in self.project.rglob("*") if path.is_file()}
        self.assertEqual(files, {f"packets/{mode}.md" for mode in ("discover", "design", "critique", "delivery")})

    def test_missing_screenshots_produce_a_blocked_critique_packet_not_a_review(self) -> None:
        result = self.prepare("critique", "-o", "critique.md")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["evidence_status"], "missing-evidence")
        self.assertEqual(report["visual_review_status"], "BLOCKED")
        self.assertEqual(report["execution_status"], "not_performed")
        packet = (self.project / "critique.md").read_text(encoding="utf-8")
        self.assertIn('"visual_review_status": "BLOCKED"', packet)

    def test_supplied_screenshot_remains_unreviewed_and_blind_packet_omits_source_text(self) -> None:
        shot = self.project / "screen.png"
        shot.write_bytes(png_bytes(320, 200))
        source = self.project / "implementation.md"
        private_claim = "The previous author says this implementation is perfect: unique-claim-9147."
        source.write_text(private_claim, encoding="utf-8")
        result = self.prepare("critique", "-i", "screen.png", "-f", "implementation.md", "-o", "review-task.md")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["evidence_status"], "awaiting-inspection")
        self.assertEqual(report["visual_review_status"], "NOT_PERFORMED")
        packet = (self.project / "review-task.md").read_text(encoding="utf-8")
        self.assertIn("320x200", packet)
        self.assertIn(str(shot), packet)
        self.assertNotIn(private_claim, packet)
        self.assertEqual(source.read_text(encoding="utf-8"), private_claim)

    def test_explicit_context_outside_project_is_read_only_and_utf8_survives(self) -> None:
        context = self.root / "brief.txt"
        original = "真实需求：桌面和手机都能使用。\n```\n数据里也可以含 Markdown。\n"
        context.write_text(original, encoding="utf-8")
        result = self.prepare("design", "-f", str(context), "-o", "design.md")
        self.assertEqual(result.returncode, 0, result.stderr)
        packet = (self.project / "design.md").read_text(encoding="utf-8")
        self.assertIn("真实需求", packet)
        self.assertIn(str(context), packet)
        self.assertEqual(context.read_text(encoding="utf-8"), original)

    def test_prepare_requires_an_explicit_markdown_target(self) -> None:
        missing = self.prepare("design")
        self.assertEqual(missing.returncode, 2)
        self.assertIn("error=invalid_args", missing.stderr)
        wrong_extension = self.prepare("design", "-o", "app.html")
        self.assertNotEqual(wrong_extension.returncode, 0)
        self.assertIn("error=invalid_output", wrong_extension.stderr)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_output_cannot_escape_project_by_parent_or_absolute_path(self) -> None:
        for target in ("../escape.md", str(self.root / "absolute.md")):
            with self.subTest(target=target):
                result = self.prepare("delivery", "-o", target)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("error=output_outside_project", result.stderr)
        self.assertFalse((self.root / "escape.md").exists())
        self.assertFalse((self.root / "absolute.md").exists())

    def test_output_cannot_escape_project_through_a_symlink(self) -> None:
        outside = self.root / "outside"
        outside.mkdir()
        link = self.project / "linked"
        try:
            link.symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("This platform cannot create directory symlinks")
        result = self.prepare("design", "-o", "linked/task.md")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("error=output_outside_project", result.stderr)
        self.assertEqual(list(outside.iterdir()), [])

    def test_existing_file_is_never_overwritten_even_when_it_is_input(self) -> None:
        target = self.project / "brief.md"
        target.write_text("user-owned original", encoding="utf-8")
        result = self.prepare("design", "-f", "brief.md", "-o", "brief.md")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("error=output_exists", result.stderr)
        self.assertEqual(target.read_text(encoding="utf-8"), "user-owned original")

    def test_invalid_or_empty_image_is_rejected_before_writing_packet(self) -> None:
        for payload in (b"not an image", b""):
            with self.subTest(payload=payload):
                (self.project / "invalid.png").write_bytes(payload)
                result = self.prepare("critique", "-i", "invalid.png", "-o", "never.md")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("error=invalid_image", result.stderr)
                self.assertFalse((self.project / "never.md").exists())

    def test_input_budgets_fail_without_partial_packet(self) -> None:
        (self.project / "context.txt").write_text("12345", encoding="utf-8")
        (self.project / "screen.png").write_bytes(png_bytes(2, 2))
        cases = (
            (("-f", "context.txt", "--max-chars", "4"), "context_too_large"),
            (("-i", "screen.png", "--max-image-bytes", "4"), "image_too_large"),
        )
        for extra, error in cases:
            with self.subTest(error=error):
                result = self.prepare("design", *extra, "-o", "never.md")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"error={error}", result.stderr)
                self.assertFalse((self.project / "never.md").exists())

    def test_empty_goal_and_missing_project_are_rejected(self) -> None:
        empty = self.run_cli("prepare", "discover", "  ", "--project", str(self.project), "-o", "never.md")
        self.assertNotEqual(empty.returncode, 0)
        self.assertIn("error=invalid_task", empty.stderr)
        missing = self.run_cli("prepare", "design", "task", "--project", str(self.root / "missing"), "-o", "never.md")
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("error=project_not_found", missing.stderr)
        self.assertFalse((self.root / "missing").exists())

    def test_validate_html_checks_content_without_mutating_file(self) -> None:
        path = self.project / "page.html"
        good = "<!doctype html><html><head><title>Demo</title></head><body><h1>Useful</h1></body></html>"
        path.write_text(good, encoding="utf-8")
        result = self.run_cli("validate", "html", str(path))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(path.read_text(encoding="utf-8"), good)
        path.write_text("<div>incomplete</div>", encoding="utf-8")
        invalid = self.run_cli("validate", "html", str(path))
        self.assertNotEqual(invalid.returncode, 0)
        self.assertIn("error=invalid_generated_output", invalid.stderr)
        self.assertEqual(path.read_text(encoding="utf-8"), "<div>incomplete</div>")

    def test_validate_svg_fixes_ampersands_only_when_explicitly_requested(self) -> None:
        path = self.project / "mark.svg"
        original = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 20"><text>A & B</text></svg>'
        path.write_text(original, encoding="utf-8")
        invalid = self.run_cli("validate", "svg", str(path))
        self.assertNotEqual(invalid.returncode, 0)
        self.assertIn("error=invalid_generated_output", invalid.stderr)
        self.assertEqual(path.read_text(encoding="utf-8"), original)
        fixed = self.run_cli("validate", "svg", str(path), "--fix-amp")
        self.assertEqual(fixed.returncode, 0, fixed.stderr)
        parsed = ET.fromstring(path.read_text(encoding="utf-8"))
        self.assertEqual(parsed[0].text, "A & B")
        self.assertIn("A &amp; B", path.read_text(encoding="utf-8"))

    def test_fix_amp_preserves_valid_literal_xml_sections(self) -> None:
        cases = (
            "<svg><text><![CDATA[A & B]]></text></svg>\n",
            "<svg><!-- keep A & B\nand C && D --><text>Ready</text></svg>\n",
            "<svg><?render keep A & B?><text>Ready</text></svg>\n",
        )
        for original in cases:
            with self.subTest(original=original):
                path = self.project / "literal.svg"
                path.write_text(original, encoding="utf-8")
                result = self.run_cli("validate", "svg", str(path), "--fix-amp")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_fix_amp_repairs_text_and_attributes_without_changing_cdata_or_comments(self) -> None:
        path = self.project / "mixed.svg"
        original = (
            '<svg><!-- keep A & B --><text aria-label="A & B">A & B</text>'
            '<script><![CDATA[\nif (a && b) run();\n]]></script></svg>'
        )
        path.write_text(original, encoding="utf-8")
        result = self.run_cli("validate", "svg", str(path), "--fix-amp")
        self.assertEqual(result.returncode, 0, result.stderr)
        repaired = path.read_text(encoding="utf-8")
        parsed = ET.fromstring(repaired)
        self.assertEqual(parsed.find("text").text, "A & B")
        self.assertEqual(parsed.find("text").get("aria-label"), "A & B")
        self.assertEqual(parsed.find("script").text, "\nif (a && b) run();\n")
        self.assertIn("<!-- keep A & B -->", repaired)
        self.assertIn('aria-label="A &amp; B">A &amp; B</text>', repaired)

    def test_validate_rejects_whole_markdown_wrapped_files_without_rewriting_them(self) -> None:
        cases = (
            ("html", "<!doctype html><html><head></head><body>Useful</body></html>", ()),
            ("svg", '<svg xmlns="http://www.w3.org/2000/svg"><text>A &amp; B</text></svg>', ()),
            ("svg", '<svg xmlns="http://www.w3.org/2000/svg"><text>A & B</text></svg>', ("--fix-amp",)),
        )
        for kind, raw, extra in cases:
            with self.subTest(kind=kind, extra=extra):
                path = self.project / f"wrapped.{kind}"
                original = f"```{kind}\n{raw}\n```\n"
                path.write_text(original, encoding="utf-8")
                result = self.run_cli("validate", kind, str(path), *extra)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("error=invalid_generated_output", result.stderr)
                self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_validate_svg_rejects_wrong_root_or_namespace_even_when_fixing_ampersands(self) -> None:
        cases = (
            "<svgsvg><text>A & B</text></svgsvg>",
            '<svgsvg xmlns="http://www.w3.org/2000/svg"><text>A & B</text></svgsvg>',
            '<svg xmlns="urn:not-svg"><text>A & B</text></svg>',
        )
        for original in cases:
            with self.subTest(original=original):
                path = self.project / "wrong-root.svg"
                path.write_text(original, encoding="utf-8")
                result = self.run_cli("validate", "svg", str(path), "--fix-amp")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("error=invalid_generated_output", result.stderr)
                self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_validate_svg_accepts_exact_svg_root_with_svg_or_no_namespace(self) -> None:
        for original in ("<svg/>", '<svg xmlns="http://www.w3.org/2000/svg"/>'):
            with self.subTest(original=original):
                path = self.project / "valid-root.svg"
                path.write_text(original, encoding="utf-8")
                result = self.run_cli("validate", "svg", str(path))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(path.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
