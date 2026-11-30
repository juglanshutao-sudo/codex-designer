#!/usr/bin/env python3
"""Install this skill for Codex using only the Python standard library."""

from __future__ import annotations

import argparse
import datetime as dt
import pathlib
import shutil
import sys
import tempfile
import uuid


SOURCE_ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL_NAME = "codex-designer"
REQUIRED_FILES = ("SKILL.md", "LICENSE")
OPTIONAL_DIRECTORIES = ("agents", "references", "scripts", "prompts", "examples", "templates")
IGNORE_FILES = shutil.ignore_patterns(".git", "__pycache__", "*.pyc", "*.pyo", "tests")


class InstallationError(Exception):
    """An installation cannot proceed without risking existing content."""


def check_target(target: pathlib.Path, *, update: bool) -> bool:
    """Refuse symlinks and require explicit permission to replace a directory."""
    if target.is_symlink():
        raise InstallationError(f"Refusing to replace a symlink: {target}")
    if not target.exists():
        return False
    if not target.is_dir():
        raise InstallationError(f"The installation path is not a directory: {target}")
    if not update:
        raise InstallationError(f"Skill already exists at {target}. Use --update to back it up and replace it.")
    return True


def copy_payload(staging: pathlib.Path) -> None:
    """Copy the distributable skill files, without repository or test content."""
    for name in REQUIRED_FILES:
        source = SOURCE_ROOT / name
        if not source.is_file():
            raise InstallationError(f"Required skill file is missing: {source}")
        shutil.copy2(source, staging / name)
    for name in OPTIONAL_DIRECTORIES:
        source = SOURCE_ROOT / name
        if not source.exists():
            continue
        if not source.is_dir():
            raise InstallationError(f"Expected a skill directory: {source}")
        shutil.copytree(source, staging / name, ignore=IGNORE_FILES)


def unique_backup_path(backup_root: pathlib.Path) -> pathlib.Path:
    """Keep old skills outside the scanned skills directory with unique names."""
    while True:
        timestamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        candidate = backup_root / f"{SKILL_NAME}-{timestamp}-{uuid.uuid4().hex[:12]}"
        if not candidate.exists() and not candidate.is_symlink():
            return candidate


def install_skill(agents_dir: pathlib.Path, *, update: bool = False) -> tuple[pathlib.Path, pathlib.Path | None]:
    """Stage a complete copy, then rename it into place with update rollback.

    Each rename is atomic on the destination filesystem. Updating a nonempty
    directory requires two renames on Windows and POSIX; if activation fails,
    restore the old directory from its backup before reporting the error.
    """
    skills_dir = agents_dir / "skills"
    target = skills_dir / SKILL_NAME
    check_target(target, update=update)
    skills_dir.mkdir(parents=True, exist_ok=True)
    staging = pathlib.Path(tempfile.mkdtemp(prefix=f".{SKILL_NAME}-install-", dir=skills_dir))
    backup: pathlib.Path | None = None
    try:
        copy_payload(staging)
        # Recheck after copying so a newly created target is also protected.
        if check_target(target, update=update):
            backup_root = agents_dir / "skill-backups"
            backup_root.mkdir(parents=True, exist_ok=True)
            backup = unique_backup_path(backup_root)
            target.replace(backup)
        try:
            staging.replace(target)
        except BaseException as activation_error:
            if backup is not None:
                try:
                    if target.exists() or target.is_symlink():
                        raise InstallationError(f"Another entry now occupies {target}")
                    backup.replace(target)
                except (OSError, InstallationError) as restore_error:
                    raise InstallationError(
                        f"Installation failed ({activation_error}); the previous skill is preserved at "
                        f"{backup}. Automatic restore failed: {restore_error}"
                    ) from activation_error
            raise
        return target, backup
    finally:
        if staging.exists():
            shutil.rmtree(staging)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install the codex-designer skill for Codex.")
    destination = parser.add_mutually_exclusive_group(required=True)
    destination.add_argument(
        "--project", type=pathlib.Path, metavar="DIR",
        help="Install into an existing project's .agents/skills directory.",
    )
    destination.add_argument(
        "--user", action="store_true",
        help="Install into ~/.agents/skills for the current user.",
    )
    parser.add_argument("--update", action="store_true", help="Back up and replace an existing installation.")
    args = parser.parse_args(argv)

    if args.project is not None:
        project = args.project.expanduser().resolve()
        if not project.is_dir():
            parser.error(f"--project must name an existing directory: {project}")
        agents_dir = project / ".agents"
    else:
        agents_dir = pathlib.Path.home() / ".agents"

    try:
        target, backup = install_skill(agents_dir, update=args.update)
    except (OSError, InstallationError) as exc:
        print("error=install_failed", file=sys.stderr)
        print(f"message={exc}", file=sys.stderr)
        return 1

    print(f"installed_skill={target}")
    if backup is not None:
        print(f"backup_path={backup}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
