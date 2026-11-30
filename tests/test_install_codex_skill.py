"""Offline installation tests using disposable source and destination trees."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


INSTALLER_SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "install_codex_skill.py"


class InstallCodexSkillTests(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(INSTALLER_SCRIPT.is_file(), "The Codex skill installer must exist.")
        temporary = tempfile.TemporaryDirectory(prefix="codex-skill-install-test-")
        self.addCleanup(temporary.cleanup)
        self.root = pathlib.Path(temporary.name)
        self.source = self.root / "source"
        self.project = self.root / "project"
        self.project.mkdir()
        self.target = self.project / ".agents" / "skills" / "codex-designer"
        self.backups = self.project / ".agents" / "skill-backups"
        self.payload = {
            "SKILL.md": "---\nname: codex-designer\n---\n# Fixture skill\n",
            "LICENSE": "Fixture license\n",
            "agents/openai.yaml": "display_name: Fixture designer\n",
            "references/design.md": "Fixture design reference\n",
            "scripts/helper.py": "print('fixture helper')\n",
            "prompts/base.md": "Fixture prompt\n",
            "examples/sample.html": "<!doctype html><title>Fixture</title>\n",
            "templates/codex-random-AGENTS.md": "# Optional Codex instructions\n",
        }
        for name, text in self.payload.items():
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.installer = self.source / "scripts" / INSTALLER_SCRIPT.name
        shutil.copy2(INSTALLER_SCRIPT, self.installer)

    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(self.installer), *args],
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )

    def load_installer(self):
        spec = importlib.util.spec_from_file_location("installer_under_test", self.installer)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def create_existing_install(self) -> None:
        self.target.mkdir(parents=True)
        (self.target / "SKILL.md").write_text("Existing skill\n", encoding="utf-8")
        (self.target / "keep.txt").write_text("Existing local customization\n", encoding="utf-8")

    def assert_existing_install_intact(self) -> None:
        self.assertEqual((self.target / "SKILL.md").read_text(encoding="utf-8"), "Existing skill\n")
        self.assertEqual(
            (self.target / "keep.txt").read_text(encoding="utf-8"),
            "Existing local customization\n",
        )
        self.assertEqual({path.name for path in self.target.iterdir()}, {"SKILL.md", "keep.txt"})

    def test_installs_complete_payload_without_repository_or_test_files(self) -> None:
        ignored_files = (
            ".git/config",
            "tests/test_root.py",
            "README.md",
            "scripts/.git/config",
            "scripts/__pycache__/helper.pyc",
            "scripts/helper.pyc",
            "scripts/tests/test_nested.py",
        )
        for name in ignored_files:
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("Do not install\n", encoding="utf-8")

        result = self.run_cli("--project", str(self.project))

        self.assertEqual(result.returncode, 0, result.stderr)
        for name, text in self.payload.items():
            self.assertTrue((self.target / name).is_file(), name)
            self.assertEqual((self.target / name).read_text(encoding="utf-8"), text)
        self.assertEqual(
            (self.target / "scripts" / INSTALLER_SCRIPT.name).read_bytes(),
            INSTALLER_SCRIPT.read_bytes(),
        )
        for name in ignored_files:
            self.assertFalse((self.target / name).exists(), name)
        self.assertEqual(list(self.target.parent.iterdir()), [self.target])
        self.assertFalse(self.backups.exists())

    def test_optional_directories_can_be_absent(self) -> None:
        shutil.rmtree(self.source / "agents")
        shutil.rmtree(self.source / "prompts")

        result = self.run_cli("--project", str(self.project))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.target / "SKILL.md").is_file())
        self.assertTrue((self.target / "scripts" / INSTALLER_SCRIPT.name).is_file())
        self.assertFalse((self.target / "agents").exists())
        self.assertFalse((self.target / "prompts").exists())

    def test_existing_install_requires_update_and_remains_unchanged(self) -> None:
        self.create_existing_install()

        result = self.run_cli("--project", str(self.project))

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--update", result.stderr)
        self.assert_existing_install_intact()
        self.assertFalse(self.backups.exists())
        self.assertEqual(list(self.target.parent.iterdir()), [self.target])

    def test_update_preserves_unique_backups_outside_the_skills_directory(self) -> None:
        self.create_existing_install()

        first = self.run_cli("--project", str(self.project), "--update")

        self.assertEqual(first.returncode, 0, first.stderr)
        backup_dirs = list(self.backups.iterdir())
        self.assertEqual(len(backup_dirs), 1)
        first_backup = backup_dirs[0]
        self.assertTrue(first_backup.name.startswith("codex-designer-"))
        self.assertEqual((first_backup / "SKILL.md").read_text(encoding="utf-8"), "Existing skill\n")
        self.assertTrue((first_backup / "keep.txt").is_file())
        self.assertFalse((self.target / "keep.txt").exists())
        self.assertEqual((self.target / "SKILL.md").read_text(encoding="utf-8"), self.payload["SKILL.md"])

        second = self.run_cli("--project", str(self.project), "--update")

        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(len(list(self.backups.iterdir())), 2)
        self.assertTrue((first_backup / "keep.txt").is_file())
        self.assertEqual(list(self.target.parent.iterdir()), [self.target])

    def test_symlink_target_is_refused_even_with_update(self) -> None:
        external = self.root / "external"
        external.mkdir()
        marker = external / "keep.txt"
        marker.write_text("External content\n", encoding="utf-8")
        self.target.parent.mkdir(parents=True)
        try:
            self.target.symlink_to(external, target_is_directory=True)
        except (NotImplementedError, OSError) as exc:
            self.skipTest(f"This platform cannot create test symlinks: {exc}")

        for extra in ((), ("--update",)):
            with self.subTest(args=extra):
                result = self.run_cli("--project", str(self.project), *extra)
                self.assertNotEqual(result.returncode, 0)
                self.assertTrue(self.target.is_symlink())
                self.assertEqual(marker.read_text(encoding="utf-8"), "External content\n")
                self.assertFalse((external / "SKILL.md").exists())
                self.assertFalse(self.backups.exists())

    def test_copy_failure_leaves_existing_install_and_creates_no_backup(self) -> None:
        self.create_existing_install()
        installer = self.load_installer()
        with patch.object(installer.shutil, "copytree", side_effect=OSError("Simulated copy failure")), \
             contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            result = installer.main(["--project", str(self.project), "--update"])

        self.assertNotEqual(result, 0)
        self.assert_existing_install_intact()
        self.assertFalse(self.backups.exists())
        self.assertEqual(list(self.target.parent.iterdir()), [self.target])

    def test_activation_failure_restores_existing_install(self) -> None:
        self.create_existing_install()
        installer = self.load_installer()
        original_replace = pathlib.Path.replace

        def fail_activation(path: pathlib.Path, destination: pathlib.Path):
            if path.name.startswith(".codex-designer-install-"):
                raise OSError("Simulated activation failure")
            return original_replace(path, destination)

        with patch.object(pathlib.Path, "replace", fail_activation), \
             contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            result = installer.main(["--project", str(self.project), "--update"])

        self.assertNotEqual(result, 0)
        self.assert_existing_install_intact()
        self.assertEqual(list(self.target.parent.iterdir()), [self.target])
        self.assertEqual(list(self.backups.iterdir()), [])

    def test_missing_required_source_preserves_existing_install(self) -> None:
        self.create_existing_install()
        (self.source / "SKILL.md").unlink()

        result = self.run_cli("--project", str(self.project), "--update")

        self.assertNotEqual(result.returncode, 0)
        self.assert_existing_install_intact()
        self.assertFalse(self.backups.exists())

    def test_destination_arguments_require_one_existing_project_or_user_mode(self) -> None:
        missing = self.root / "missing-project"
        not_directory = self.root / "file.txt"
        not_directory.write_text("Not a project directory\n", encoding="utf-8")
        for arguments in (
            (),
            ("--user", "--project", str(self.project)),
            ("--project", str(missing)),
            ("--project", str(not_directory)),
        ):
            with self.subTest(arguments=arguments):
                result = self.run_cli(*arguments)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(self.target.exists())
        self.assertFalse(missing.exists())

    def test_user_install_uses_an_isolated_home_directory(self) -> None:
        installer = self.load_installer()
        fake_home = self.root / "temporary-user-home"
        fake_home.mkdir()
        with patch.object(pathlib.Path, "home", return_value=fake_home), \
             contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            result = installer.main(["--user"])

        self.assertEqual(result, 0)
        user_target = fake_home / ".agents" / "skills" / "codex-designer"
        self.assertEqual((user_target / "SKILL.md").read_text(encoding="utf-8"), self.payload["SKILL.md"])
        self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
