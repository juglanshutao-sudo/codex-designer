#!/usr/bin/env python3
"""Antigravity + Codex Designer CLI (zero external API).

Supports two coordinated workflows for UI/UX design and implementation:
1. Context assembly & validation (`prepare`, `validate`) for Antigravity acting as
   Design Director & Independent UI/UX Acceptance Reviewer.
2. Local Codex Desktop orchestration (`doctor`, `threads`, `baseline`, `dispatch`)
   using `codex.exe queue --thread <ID> --resume` with zero ZenMux/Grok API keys.
"""

from __future__ import annotations

import argparse
import datetime as dt
import glob
import os
import pathlib
import re
import secrets
import shutil
import sqlite3
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from typing import Iterable

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from design_prompts import (  # noqa: E402
    ASSET_OUTPUT_TYPES,
    COMMAND_PROMPTS,
    COMMON_RULES,
    READABLE_OUTPUT_REQUIRED_COMMANDS,
    SYSTEM_ROLES,
    VALID_COMMANDS,
)

DEFAULT_OUTPUT_DIR = pathlib.Path(".codex-designer")
DEFAULT_TASKS_DIR = pathlib.Path(".codex-tasks")
DEFAULT_MAX_CHARS = 260_000
DEFAULT_MAX_IMAGE_BYTES = 8_000_000
DEFAULT_CODEX_HOME = pathlib.Path(os.environ.get("CODEX_HOME", "~/.codex")).expanduser()

HTML_FORBIDDEN_PATTERNS = (
    (
        "file_url",
        re.compile(r"file://", re.IGNORECASE),
        "Generated HTML contains a local file:// URL.",
        "Replace local file:// links with relative web/data URLs.",
    ),
    (
        "markdown_fence",
        re.compile(r"```"),
        "Generated HTML contains Markdown code fences.",
        "Output raw HTML source only without ``` fences.",
    ),
)

SUPPORTED_IMAGE_MIME_BY_EXT = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


def fail(error: str, message: str, hint: str | None = None, code: int = 1) -> None:
    """Emit structured key=value failure output to stderr and exit."""
    print(f"error={error}", file=sys.stderr)
    print(f"message={message}", file=sys.stderr)
    if hint:
        print(f"hint={hint}", file=sys.stderr)
    raise SystemExit(code)


class DesignerArgumentParser(argparse.ArgumentParser):
    """ArgumentParser that formats CLI errors using stable key=value lines."""

    def error(self, message: str) -> None:
        fail(
            "invalid_args",
            message,
            f"Run `{self.prog} --help` for usage.",
            code=2,
        )


def normalize_win_path(path_value: str | pathlib.Path) -> str:
    """Normalize paths consistently across Windows drive/slash differences."""
    return os.path.normcase(os.path.normpath(os.path.abspath(str(path_value))))


def resolve_input_path(path_text: str) -> pathlib.Path:
    """Resolve user path or file:// URI into a pathlib.Path."""
    cleaned = path_text.strip()
    if cleaned.lower().startswith("file:///"):
        cleaned = cleaned[8:] if os.name == "nt" else cleaned[7:]
    elif cleaned.lower().startswith("file://"):
        cleaned = cleaned[7:]
    return pathlib.Path(cleaned).expanduser()


def parse_command_list(command_text: str, allow_implement: bool = False) -> list[str]:
    """Parse single or comma/plus-separated design commands."""
    parts = [part.strip().lower() for part in re.split(r"[,+]", command_text) if part.strip()]
    if not parts:
        fail(
            "invalid_args",
            "Missing command.",
            "Use ui, ux, ui,ux, direction, html, or svg.",
            code=2,
        )
    allowed = set(VALID_COMMANDS)
    if allow_implement:
        allowed.add("implement")
    unknown = [cmd for cmd in parts if cmd not in allowed]
    if unknown:
        fail(
            "invalid_args",
            f"Unknown design command: {', '.join(unknown)}",
            f"Valid commands: {', '.join(sorted(allowed))}.",
            code=2,
        )
    unique: list[str] = []
    seen: set[str] = set()
    for cmd in parts:
        if cmd not in seen:
            unique.append(cmd)
            seen.add(cmd)
    if len(unique) > 1 and any(cmd in ASSET_OUTPUT_TYPES or cmd == "implement" for cmd in unique):
        fail(
            "invalid_args",
            "Multiple commands are only supported for markdown review commands (e.g. ui,ux).",
            "Run html, svg, or implement as a separate command.",
            code=2,
        )
    return unique


def read_text_file(path_text: str) -> tuple[pathlib.Path, str]:
    """Read a UTF-8 text file for context bundling."""
    path = resolve_input_path(path_text)
    if not path.exists():
        fail("file_not_found", f"File does not exist: {path}", "Check the file path.")
    if not path.is_file():
        fail("not_a_file", f"Path is not a file: {path}", "Pass a file path with -f.")
    try:
        return path.resolve(), path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        fail(
            "not_utf8",
            f"File is not UTF-8 text: {path}",
            "Pass UTF-8 source, style, markup, or markdown files.",
        )


def parse_image_dimensions(data: bytes, mime: str) -> tuple[int, int] | None:
    """Read pixel width and height from PNG, GIF, JPEG, or WebP headers in pure Python."""
    try:
        if mime == "image/png" and len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", data[16:24])
        if mime == "image/gif" and len(data) >= 10 and data[:6] in (b"GIF87a", b"GIF89a"):
            return struct.unpack("<HH", data[6:10])
        if mime == "image/webp" and len(data) >= 30 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            chunk = data[12:16]
            if chunk == b"VP8 " and len(data) >= 30:
                w, h = struct.unpack("<HH", data[26:30])
                return w & 0x3FFF, h & 0x3FFF
            if chunk == b"VP8L" and len(data) >= 25:
                b0, b1, b2, b3 = data[21:25]
                w = 1 + (b0 | ((b1 & 0x3F) << 8))
                h = 1 + (((b1 & 0xC0) >> 6) | (b2 << 2) | ((b3 & 0x0F) << 10))
                return w, h
            if chunk == b"VP8X" and len(data) >= 30:
                w = 1 + int.from_bytes(data[24:27], "little")
                h = 1 + int.from_bytes(data[27:30], "little")
                return w, h
        if mime == "image/jpeg" and len(data) >= 4 and data[:2] == b"\xff\xd8":
            idx = 2
            while idx + 4 < len(data):
                if data[idx] != 0xFF:
                    break
                marker = data[idx + 1]
                idx += 2
                if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                    continue
                if idx + 2 > len(data):
                    break
                seg_len = struct.unpack(">H", data[idx : idx + 2])[0]
                if marker in {
                    0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                    0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
                } and idx + 7 <= len(data):
                    h, w = struct.unpack(">HH", data[idx + 3 : idx + 7])
                    return w, h
                idx += seg_len
    except (OSError, struct.error, IndexError):
        return None
    return None


def inspect_image(path_text: str, max_image_bytes: int = DEFAULT_MAX_IMAGE_BYTES) -> dict[str, object]:
    """Validate an image file and collect dimensions, MIME, and byte size."""
    path = resolve_input_path(path_text)
    if not path.exists():
        fail("image_not_found", f"Image does not exist: {path}", "Check the screenshot/reference path.")
    if not path.is_file():
        fail("not_an_image_file", f"Path is not a file: {path}", "Pass an image file with -i.")
    ext = path.suffix.lower()
    mime = SUPPORTED_IMAGE_MIME_BY_EXT.get(ext)
    if not mime:
        fail(
            "unsupported_image",
            f"Unsupported image extension: {path}",
            "Supported formats: PNG, JPEG, WebP, GIF.",
        )
    data = path.read_bytes()
    if len(data) > max_image_bytes:
        fail(
            "image_too_large",
            f"Image exceeds size limit: {path} ({len(data)} bytes > {max_image_bytes} bytes).",
            "Compress or crop the screenshot before referencing.",
        )
    dims = parse_image_dimensions(data, mime)
    return {
        "path": path.resolve(),
        "mime": mime,
        "bytes": len(data),
        "dimensions": dims,
    }


def build_files_text(files: Iterable[tuple[pathlib.Path, str]], max_chars: int) -> str:
    """Format included files while enforcing the character budget."""
    file_list = list(files)
    total = 0
    for _, content in file_list:
        total += len(content)
        if total > max_chars:
            fail(
                "context_too_large",
                f"Included files exceed limit ({total} > {max_chars} chars).",
                "Pass fewer files, raise --max-chars, or pass representative design-system files.",
            )
    if len(file_list) == 1:
        path, content = file_list[0]
        return f"--- FILE: {path} ---\n\n{content}"
    parts: list[str] = []
    for path, content in file_list:
        parts.append(f"--- FILE: {path} ---\n\n{content}\n")
    return "\n".join(parts)


def build_image_manifest(images: Iterable[dict[str, object]]) -> str:
    """Render readable metadata lines for referenced images."""
    lines: list[str] = []
    for image in images:
        dims = image.get("dimensions")
        dim_text = f", {dims[0]}x{dims[1]}" if dims else ""
        lines.append(f"- {image['path']} ({image['mime']}, {image['bytes']} bytes{dim_text})")
    return "\n".join(lines)


def resolve_seed(seed_arg: str | None) -> str | None:
    """Resolve optional creative inspiration seed ('auto' generates a fresh token)."""
    if not seed_arg:
        return None
    cleaned = seed_arg.strip()
    if cleaned.lower() == "auto":
        return secrets.token_hex(8)
    return cleaned


def build_prompt_packet(
    command: str,
    task: str,
    files: list[tuple[pathlib.Path, str]],
    images: list[dict[str, object]],
    max_chars: int = DEFAULT_MAX_CHARS,
    seed: str | None = None,
) -> str:
    """Build a standalone, stateless design prompt packet for one command."""
    parts = [
        f"# Codex Designer Prompt Packet ({command})",
        f"System Role: {SYSTEM_ROLES[command]}",
        COMMON_RULES.strip(),
        COMMAND_PROMPTS[command].strip(),
    ]
    if seed:
        parts.append(
            "Hidden Inspiration Seed (do NOT render or mention this string in any visible UI, copy, or output):\n"
            f"`{seed}`\n"
            "Use the rhythm, hidden letter/digit patterns, and unexpected combinations in this seed purely to spark non-obvious layout geometry, color contrast, and typography pairing."
        )
    if files:
        parts.extend(
            [
                "Reference and context files:",
                "Use these files as reference context only; do not modify them unless explicitly tasked with implementation.",
                build_files_text(files, max_chars),
            ]
        )
    if images:
        parts.extend(["Image context (inspect directly via multimodal read_file / Codex image view):", build_image_manifest(images)])
    parts.extend(
        [
            "Final user goal:",
            task.strip(),
        ]
    )
    return "\n\n".join(parts).rstrip() + "\n"


def suffix_output_path(path: pathlib.Path, command: str) -> pathlib.Path:
    """Insert -<command> before the suffix when running multiple review commands."""
    suffix = path.suffix or ".md"
    return path.with_name(f"{path.stem}-{command}{suffix}")


def resolve_output_path(
    out_arg: str | None,
    command: str,
    output_dir: pathlib.Path,
    multiple: bool,
    force_ext: str | None = None,
) -> pathlib.Path:
    """Resolve bare filenames inside output_dir and explicit paths directly."""
    ext = force_ext or ASSET_OUTPUT_TYPES.get(command, "md")
    if not out_arg:
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        return output_dir / f"{stamp}-{command}.{ext}"
    requested = pathlib.Path(out_arg).expanduser()
    has_dir = (
        requested.is_absolute()
        or "/" in out_arg
        or (os.altsep is not None and os.altsep in out_arg)
    )
    target = requested if has_dir else (output_dir / requested)
    return suffix_output_path(target, command) if multiple else target


def strip_code_fence(content: str) -> str:
    """Strip an outer Markdown fenced block if wrapped."""
    stripped = content.strip()
    match = re.fullmatch(r"```(?:[A-Za-z0-9_-]+)?\s*\n([\s\S]*?)\n```", stripped)
    return match.group(1).strip() if match else stripped


def escape_bare_xml_ampersands(content: str) -> str:
    """Escape unescaped ampersands so SVG parses as strict XML."""
    return re.sub(
        r"&(?!#\d+;|#x[0-9A-Fa-f]+;|[A-Za-z][A-Za-z0-9._:-]*;)",
        "&amp;",
        content,
    )


def validate_html_content(content: str) -> str:
    """Validate structural integrity of a standalone HTML design draft."""
    stripped = content.strip()
    if not stripped.startswith("<"):
        fail(
            "invalid_generated_output",
            "HTML has unexpected text before the opening tag.",
            "Remove leading prose and start with <!doctype html> or <html>.",
        )
    if not re.match(r"(?is)\A\s*(<!doctype\s+html\b|<html\b)", stripped):
        fail(
            "invalid_generated_output",
            "HTML does not start with <!doctype html> or <html>.",
            "Ensure a complete standalone HTML document.",
        )
    if not re.search(r"(?is)</html\s*>\s*\Z", stripped):
        fail(
            "invalid_generated_output",
            "HTML does not end with </html>.",
            "Ensure the HTML document is complete.",
        )
    lowered = stripped.lower()
    for required in ("<head", "</head>", "<body", "</body>"):
        if required not in lowered:
            fail(
                "invalid_generated_output",
                f"Incomplete HTML: missing `{required}`.",
                "Include complete <head> and <body> elements.",
            )
    for err, pattern, msg, hint in HTML_FORBIDDEN_PATTERNS:
        if pattern.search(stripped):
            fail(f"invalid_generated_output_{err}", msg, hint)
    if re.search(r"(?is)\blorem\s+ipsum\b", stripped):
        fail(
            "invalid_generated_output_lorem_ipsum",
            "HTML contains lorem ipsum placeholder text.",
            "Replace lorem ipsum with realistic domain copy.",
        )
    return stripped + "\n"


def validate_svg_content(content: str, fix_amp: bool = False) -> str:
    """Validate strict XML integrity and root <svg> element."""
    stripped = content.strip()
    if fix_amp:
        stripped = escape_bare_xml_ampersands(stripped)
    if not stripped.startswith("<svg"):
        fail(
            "invalid_generated_output",
            "SVG does not start with <svg.",
            "Remove wrapper text or markdown fences before <svg>.",
        )
    if "```" in stripped or "file://" in stripped.lower():
        fail(
            "invalid_generated_output",
            "SVG contains markdown fences or local file:// URLs.",
            "Output raw SVG XML only.",
        )
    try:
        root = ET.fromstring(stripped)
    except ET.ParseError as error:
        fail(
            "invalid_generated_output",
            f"SVG is not valid XML: {error}",
            "Fix malformed XML tags or run with --fix-amp.",
        )
    if not root.tag.endswith("svg"):
        fail(
            "invalid_generated_output",
            "XML root element is not <svg>.",
            "Ensure <svg> is the top-level element.",
        )
    return stripped + "\n"


def find_codex_executable() -> pathlib.Path | None:
    """Dynamically locate local Codex Desktop's bundled codex.exe (or PATH fallback)."""
    env_override = os.environ.get("CODEX_CLI_PATH", "").strip()
    if env_override:
        candidate = pathlib.Path(env_override)
        if candidate.is_file():
            return candidate

    if os.name == "nt":
        try:
            ps_cmd = (
                "$pkg = Get-AppxPackage OpenAI.Codex | Sort-Object Version -Descending | Select-Object -First 1; "
                "if ($pkg) { Join-Path $pkg.InstallLocation 'app\\resources\\codex.exe' }"
            )
            res = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_cmd],
                capture_output=True,
                text=True,
                timeout=8,
            )
            if res.returncode == 0:
                out = res.stdout.strip()
                if out and pathlib.Path(out).is_file():
                    return pathlib.Path(out)
        except (OSError, subprocess.SubprocessError):
            pass

        pattern = r"C:\Program Files\WindowsApps\OpenAI.Codex_*_x64__*\app\resources\codex.exe"
        matches = sorted(glob.glob(pattern), reverse=True)
        for match in matches:
            candidate = pathlib.Path(match)
            if candidate.is_file():
                return candidate

    which = shutil.which("codex")
    return pathlib.Path(which) if which else None


def get_codex_home(codex_home: pathlib.Path | None = None) -> pathlib.Path:
    """Resolve Codex home directory dynamically at call time."""
    if codex_home is not None:
        return codex_home
    env_home = os.environ.get("CODEX_HOME", "").strip()
    if env_home:
        return pathlib.Path(env_home).expanduser()
    return DEFAULT_CODEX_HOME


def codex_db_path(codex_home: pathlib.Path | None = None) -> pathlib.Path:
    """Return path to Codex Desktop state_5.sqlite."""
    return get_codex_home(codex_home) / "state_5.sqlite"


def query_codex_threads(
    cwd_filter: pathlib.Path | None = None,
    include_archived: bool = False,
    codex_home: pathlib.Path | None = None,
) -> list[dict[str, object]]:
    """Query Codex Desktop SQLite threads read-only and filter by normalized cwd."""
    db_path = codex_db_path(codex_home)
    if not db_path.exists():
        fail(
            "codex_state_missing",
            f"Codex state database not found: {db_path}",
            "Open Codex Desktop at least once in your project folder.",
        )

    uri = f"file:{db_path.as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    con.row_factory = sqlite3.Row
    try:
        where = "" if include_archived else "WHERE archived = 0"
        rows = con.execute(
            f"""
            SELECT id, title, name, cwd, model, updated_at, archived, sandbox_policy, approval_mode
            FROM threads
            {where}
            ORDER BY updated_at DESC
            """
        ).fetchall()
    finally:
        con.close()

    normalized_target = normalize_win_path(cwd_filter) if cwd_filter else None
    results: list[dict[str, object]] = []
    for row in rows:
        row_cwd = row["cwd"] or ""
        if normalized_target and (not row_cwd or normalize_win_path(row_cwd) != normalized_target):
            continue
        results.append(
            {
                "id": row["id"],
                "title": row["name"] or row["title"] or "(untitled)",
                "cwd": row_cwd,
                "model": row["model"] or "",
                "updated_at": row["updated_at"],
                "archived": bool(row["archived"]),
                "sandbox_policy": row["sandbox_policy"],
                "approval_mode": row["approval_mode"],
            }
        )
    return results


def resolve_project_thread(
    project_dir: pathlib.Path,
    explicit_thread: str | None = None,
    allow_cwd_mismatch: bool = False,
    codex_home: pathlib.Path | None = None,
) -> dict[str, object]:
    """Bind strictly to an active Codex Desktop thread matching project_dir."""
    all_active = query_codex_threads(cwd_filter=None, include_archived=False, codex_home=codex_home)
    norm_project = normalize_win_path(project_dir)

    if explicit_thread:
        matched = [t for t in all_active if t["id"] == explicit_thread]
        if not matched:
            fail(
                "thread_not_found",
                f"Active Codex thread not found: {explicit_thread}",
                "Run `codex-designer threads` to inspect active thread IDs.",
            )
        thread = matched[0]
        thread_cwd = str(thread["cwd"] or "")
        if not allow_cwd_mismatch and (not thread_cwd or normalize_win_path(thread_cwd) != norm_project):
            fail(
                "thread_cwd_mismatch",
                f"Thread {explicit_thread} belongs to `{thread_cwd}`, not `{project_dir}`.",
                "Select a thread whose cwd matches the project root to prevent sandbox/cross-project mistakes.",
            )
        return thread

    candidates = [
        t for t in all_active
        if t["cwd"] and normalize_win_path(str(t["cwd"])) == norm_project
    ]
    if not candidates:
        fail(
            "no_matching_thread",
            f"No active Codex Desktop thread found for cwd: {project_dir}",
            "Open a conversation in Codex Desktop pointed at this folder, or pass --thread.",
        )
    if len(candidates) > 1:
        preview = "; ".join(f"{t['id']} ({t['title']})" for t in candidates[:5])
        fail(
            "ambiguous_thread",
            f"Multiple active Codex threads match `{project_dir}`: {preview}",
            "Pass `--thread <THREAD_ID>` explicitly so the wrong conversation is not queued.",
        )
    return candidates[0]


def ensure_git_baseline(project_dir: pathlib.Path, force: bool = False) -> tuple[pathlib.Path, pathlib.Path]:
    """Capture baseline git status and diff stat under .codex-tasks/ before first dispatch."""
    tasks_dir = project_dir / DEFAULT_TASKS_DIR
    tasks_dir.mkdir(parents=True, exist_ok=True)
    status_file = tasks_dir / "000-baseline-git-status.txt"
    diff_file = tasks_dir / "000-baseline-diff-stat.txt"

    if status_file.exists() and diff_file.exists() and not force:
        return status_file, diff_file

    git = shutil.which("git")
    if not git:
        status_text = "(git executable not found)\n"
        diff_text = "(git executable not found)\n"
    else:
        st_res = subprocess.run(
            [git, "status", "--short"],
            cwd=project_dir,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        df_res = subprocess.run(
            [git, "diff", "--stat"],
            cwd=project_dir,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if st_res.returncode != 0:
            status_text = f"(not a git repository or git status failed: {st_res.stderr.strip()})\n"
            diff_text = status_text
        else:
            status_text = st_res.stdout or "(clean working tree)\n"
            diff_text = df_res.stdout or "(no unstaged diff)\n"

    status_file.write_text(status_text, encoding="utf-8")
    diff_file.write_text(diff_text, encoding="utf-8")
    return status_file, diff_file


def next_task_number(tasks_dir: pathlib.Path) -> str:
    """Determine the next 3-digit task number inside .codex-tasks/."""
    highest = 0
    if tasks_dir.exists():
        for entry in tasks_dir.iterdir():
            match = re.match(r"^(\d{3})-", entry.name)
            if match:
                num = int(match.group(1))
                if num > highest:
                    highest = num
    return f"{highest + 1:03d}"


def slugify(text: str, fallback: str = "design-task") -> str:
    """Create a filesystem-safe ASCII slug."""
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return cleaned[:48] if cleaned else fallback


def build_codex_task_order(
    task_id: str,
    commands: list[str],
    task_goal: str,
    project_dir: pathlib.Path,
    report_path: pathlib.Path,
    asset_out_path: pathlib.Path | None,
    files: list[tuple[pathlib.Path, str]],
    images: list[dict[str, object]],
    allowlist: list[str],
    verify_cmds: list[str],
) -> str:
    """Assemble a codex-orchestrator compliant task order enhanced with design discipline."""
    mode_label = ",".join(commands)
    is_implement = commands == ["implement"]

    if is_implement:
        role_section = (
            "你负责根据 Antigravity 设计总监与用户已确认的设计方案实施代码与样式修改，并执行自测。\n"
            "- 优先复用项目既有组件、CSS 变量/Token、布局模式与交互规范，禁止另起炉灶重写无关架构。\n"
            "- 同时兼顾任务流状态反馈（loading / error / empty / success / disabled / hover / focus / active）。"
        )
        design_criteria = (
            "遵循任务目标中给出的 UI/UX 改动项与「Do not change」保护清单。\n\n"
            "### 工程防坑与视觉 QA 硬约束（来自 196 站实战复盘）\n"
            "1. **Tailwind v4 层叠保护**：全局 reset（如 `*, *::before, *::after { margin: 0; padding: 0; }`）必须包裹在 `@layer base { ... }` 内，禁止写在层外压零 `p-*`/`m-*` 间距。\n"
            "2. **封闭层级栈（防视频/背景遮挡）**：全屏背景视频或画布必须显式加 `z-0`，前景内容区加 `relative z-10`，抽屉/弹窗加 `z-50`。\n"
            "3. **严禁未授权装饰**：严格遵守纯色背景或 `no overlay` 要求，不擅自加环境辉光、额外渐变遮罩或多余套娃边框。\n"
            "4. **几何与裁剪边界**：滚字/翻转动画外层固定高度并加 `overflow-hidden`；CTA 药丸按钮约束宽度（`w-fit` / `min-w`）防整行拉满；偏移箭头图标确认有 `position: absolute`。\n"
            "5. **可读对比度与资源稳健性**：浅底或亮视频前景文字保证清晰对比度（必要时加 `drop-shadow` 或极性翻转）；资产使用相对路径 `./`；外部图片保留主地址并配 `onError` 兜底；字体若做开源替代需在源码注释披露。"
        )
    else:
        criteria_blocks = []
        for cmd in commands:
            criteria_blocks.append(f"### 模式规范 `{cmd}`\n\n{COMMAND_PROMPTS[cmd].strip()}")
        design_criteria = "\n\n".join(criteria_blocks)
        if asset_out_path is not None:
            role_section = (
                f"请按 `{mode_label}` 设计师规范独立产出一份方案，并将最终成品写入：\n"
                f"`{asset_out_path}`\n"
                "- 若为 `html` / `svg`，目标文件必须为纯净源码（无 Markdown 代码围栏、无 `file://`、无 `lorem ipsum`）。"
            )
        else:
            role_section = (
                f"请按 `{mode_label}` 独立设计顾问规范输出评审或设计方向。\n"
                "- 除非明确授权改代码，本轮仅输出设计评审/方向到指定产出文件或汇报中，不要擅自修改业务源码。"
            )

    file_lines = "\n".join(f"- `{path}`" for path, _ in files) if files else "- （无额外附带文件，请在允许范围内只读查看相关前端文件）"
    image_lines = build_image_manifest(images) if images else "- （无附带截图/参考图）"
    allow_lines = "\n".join(f"- `{item}`" for item in allowlist) if allowlist else (
        f"- 仅限本任务产出文件与必要前端目标文件（汇报固定写入 `{report_path}`）"
    )
    verify_lines = "\n".join(f"- `{cmd}`" for cmd in verify_cmds) if verify_cmds else "- 运行项目对应的 build / lint / test，确认页面或资产可无报错构建与加载。"

    output_contract = f"- 若有独立产出文件，请写入：`{asset_out_path}`\n" if asset_out_path else ""

    return f"""# 任务单 {task_id}：Codex Designer（{mode_label}）

## 1. 基本信息与汇报路径
- **任务编号**：`{task_id}`
- **项目根目录**：`{project_dir}`
- **本轮汇报文件（必须写入）**：`{report_path}`
{output_contract}- **基准保护**：严格保留 `.codex-tasks/000-baseline-git-status.txt` 中已有的全部未提交改动。

## 2. 本轮目标与分工边界
{role_section}

### 用户需求
{task_goal.strip()}

## 3. 参考上下文
### 参考文件
{file_lines}

### 参考图片 / 截图
{image_lines}

## 4. 允许修改清单与禁止事项
### 允许修改范围
{allow_lines}

### 严禁事项（铁律）
1. **严禁执行 `git commit`、`git reset`、`git checkout --`**。
2. 严禁修改未授权目录或删除/削弱既有测试用例。
3. 严禁脱离既有设计系统另造一套无关样式体系；若为设计评审/出稿任务，不得越权改业务源码。

## 5. 设计规范与执行准则
{design_criteria}

## 6. 必须亲自运行的自测与验收标准
### 自测命令
{verify_lines}

### 验收标准
1. 输出或代码改动完整回应上述需求，且无新增报错或回归。
2. 若产出 HTML/SVG，需保证标签闭合、无 `file://`、无 `lorem ipsum`、无 Markdown 代码围栏。
3. 将修改摘要、自测命令真实输出、涉及文件与未尽风险写入 `{report_path}`，并在对话回复 `{task_id}` 与完成状态。
"""


def queue_codex_message(
    codex_exe: pathlib.Path,
    thread_id: str,
    message: str,
) -> subprocess.CompletedProcess[str]:
    """Send a resume queue message to an existing Codex Desktop thread."""
    return subprocess.run(
        [
            str(codex_exe),
            "queue",
            "--thread",
            thread_id,
            "--message",
            message,
            "--resume",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def handle_doctor(_args: argparse.Namespace) -> int:
    """Check local Codex Desktop, SQLite, git, and Python availability."""
    codex_exe = find_codex_executable()
    db_path = codex_db_path()
    git = shutil.which("git")
    print(f"python={sys.version.split()[0]}")
    print(f"codex_exe={codex_exe if codex_exe else 'MISSING'}")
    if codex_exe:
        ver = subprocess.run([str(codex_exe), "--version"], capture_output=True, text=True)
        if ver.returncode == 0:
            print(f"codex_version={ver.stdout.strip()}")
    print(f"state_db={db_path} (exists={db_path.exists()})")
    print(f"git={git if git else 'MISSING'}")
    print("external_api=none (zero-api local mode)")
    return 0 if (codex_exe and db_path.exists()) else 1


def handle_threads(args: argparse.Namespace) -> int:
    """List Codex Desktop threads optionally filtered by --cwd."""
    cwd_path = pathlib.Path(args.cwd).resolve() if args.cwd else None
    threads = query_codex_threads(cwd_filter=cwd_path, include_archived=args.all)
    if args.json:
        import json

        print(json.dumps(threads, ensure_ascii=False, indent=2))
        return 0
    if not threads:
        print("No matching Codex Desktop threads found.")
        return 0
    for t in threads:
        arch = " [archived]" if t["archived"] else ""
        print(f"{t['id']} | {t['title']}{arch} | cwd={t['cwd']} | model={t['model']}")
    return 0


def handle_baseline(args: argparse.Namespace) -> int:
    """Capture baseline git status/diff in .codex-tasks/."""
    project_dir = pathlib.Path(args.project).resolve()
    status_file, diff_file = ensure_git_baseline(project_dir, force=args.force)
    print(f"baseline_status={status_file}")
    print(f"baseline_diff={diff_file}")
    return 0


def handle_prepare(args: argparse.Namespace) -> int:
    """Assemble stateless prompt packet(s) for Antigravity or manual review."""
    commands = parse_command_list(args.command, allow_implement=False)
    multiple = len(commands) > 1
    missing_out = [c for c in commands if c in READABLE_OUTPUT_REQUIRED_COMMANDS]
    if missing_out and not args.out:
        fail(
            "missing_output",
            f"`{', '.join(missing_out)}` requires -o with a readable filename.",
            f"Example: codex-designer prepare {args.command} \"...\" -o review.md",
        )
    files = [read_text_file(p) for p in args.file]
    images = [inspect_image(p, args.max_image_bytes) for p in args.image]
    project_dir = pathlib.Path(args.project).resolve()
    out_dir = project_dir / DEFAULT_OUTPUT_DIR

    seed = resolve_seed(getattr(args, "seed", None))
    for cmd in commands:
        packet = build_prompt_packet(cmd, args.task, files, images, max_chars=args.max_chars, seed=seed)
        out_path = resolve_output_path(args.out, cmd, out_dir, multiple, force_ext="md")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(packet, encoding="utf-8")
        label = f"[{cmd}]" if multiple else ""
        print(f"prompt_path{label}={out_path}")
    return 0


def handle_validate(args: argparse.Namespace) -> int:
    """Validate HTML or SVG output integrity."""
    path = resolve_input_path(args.path)
    if not path.is_file():
        fail("file_not_found", f"File does not exist: {path}", "Provide a valid HTML or SVG file.")
    raw = strip_code_fence(path.read_text(encoding="utf-8"))
    if args.kind == "html":
        validate_html_content(raw)
    else:
        normalized = validate_svg_content(raw, fix_amp=args.fix_amp)
        if args.fix_amp:
            path.write_text(normalized, encoding="utf-8")
    print(f"integrity=passed")
    print(f"validated_path={path.resolve()}")
    return 0


def handle_dispatch(args: argparse.Namespace) -> int:
    """Create a .codex-tasks/ task order and queue it to local Codex Desktop."""
    commands = parse_command_list(args.command, allow_implement=True)
    project_dir = pathlib.Path(args.project).resolve()
    if not project_dir.is_dir():
        fail("project_not_found", f"Project directory does not exist: {project_dir}", "Pass a valid --project path.")

    files = [read_text_file(p) for p in args.file]
    images = [inspect_image(p, args.max_image_bytes) for p in args.image]

    tasks_dir = project_dir / DEFAULT_TASKS_DIR
    tasks_dir.mkdir(parents=True, exist_ok=True)
    ensure_git_baseline(project_dir, force=False)

    task_id = args.task_id or next_task_number(tasks_dir)
    slug = slugify(args.name or f"{'-'.join(commands)}-design")
    round_num = args.round
    if round_num < 1 or round_num > 3:
        fail(
            "invalid_round",
            f"Unsupported round number: {round_num}",
            "Initial round is 1; rework rounds are capped at 2 and 3 (max 2 rework rounds).",
            code=2,
        )
    if round_num == 1:
        task_path = tasks_dir / f"{task_id}-{slug}.md"
    else:
        task_path = tasks_dir / f"{task_id}-{slug}-rework-r{round_num - 1}.md"
    report_path = tasks_dir / f"{task_id}-{slug}-report-r{round_num}.md"

    asset_out_paths: list[tuple[str, pathlib.Path]] = []
    if args.out:
        for cmd in commands:
            asset_out_paths.append(
                (cmd, resolve_output_path(args.out, cmd, project_dir / DEFAULT_OUTPUT_DIR, len(commands) > 1))
            )
    elif commands[0] in ASSET_OUTPUT_TYPES:
        asset_out_paths.append(
            (commands[0], project_dir / DEFAULT_OUTPUT_DIR / f"{task_id}-{slug}.{ASSET_OUTPUT_TYPES[commands[0]]}")
        )

    asset_out_path = asset_out_paths[0][1] if len(asset_out_paths) == 1 else None

    order_text = build_codex_task_order(
        task_id=task_id,
        commands=commands,
        task_goal=args.task,
        project_dir=project_dir,
        report_path=report_path,
        asset_out_path=asset_out_path,
        files=files,
        images=images,
        allowlist=args.allow,
        verify_cmds=args.verify,
    )
    if len(asset_out_paths) > 1:
        extra_outputs = "\n".join(f"- `{cmd}` 产出文件：`{p}`" for cmd, p in asset_out_paths)
        order_text += f"\n## 7. 多命令独立产出路径\n{extra_outputs}\n"
    task_path.write_text(order_text, encoding="utf-8")

    print(f"task_path={task_path}")
    print(f"report_path={report_path}")
    if len(asset_out_paths) == 1:
        print(f"output_path={asset_out_paths[0][1]}")
    else:
        for cmd, path in asset_out_paths:
            print(f"output_path[{cmd}]={path}")

    if args.dry_run:
        print("queued=false (dry-run)")
        return 0

    thread = resolve_project_thread(
        project_dir=project_dir,
        explicit_thread=args.thread,
        allow_cwd_mismatch=args.allow_cwd_mismatch,
    )
    codex_exe = find_codex_executable()
    if not codex_exe:
        fail(
            "codex_not_found",
            "Could not locate OpenAI.Codex codex.exe on this machine.",
            "Ensure Codex Desktop is installed or set CODEX_CLI_PATH.",
        )

    queue_msg = (
        f"请读取并执行任务单【{task_path}】。"
        f"完成修改和自测后，把结果写入【{report_path}】，并在本对话回复任务编号和完成状态。不要 git commit。"
    )
    result = queue_codex_message(codex_exe, str(thread["id"]), queue_msg)
    if result.returncode != 0:
        fail(
            "codex_queue_failed",
            f"codex queue exited with code {result.returncode}.",
            (result.stderr or result.stdout).strip()[:800],
        )

    print(f"thread_id={thread['id']}")
    print(f"codex_exe={codex_exe}")
    print("queued=true")
    return 0


def build_parser() -> DesignerArgumentParser:
    """Build top-level argparse specification."""
    parser = DesignerArgumentParser(
        prog="codex-designer",
        description="Antigravity + Codex Desktop UI/UX design orchestrator (zero external API).",
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_doc = sub.add_parser("doctor", help="Check local Python, Codex Desktop executable, and state DB.")
    p_doc.set_defaults(func=handle_doctor)

    p_thr = sub.add_parser("threads", help="List active Codex Desktop threads from state_5.sqlite.")
    p_thr.add_argument("--cwd", help="Filter threads whose cwd exactly matches this directory.")
    p_thr.add_argument("--all", action="store_true", help="Include archived threads.")
    p_thr.add_argument("--json", action="store_true", help="Output JSON.")
    p_thr.set_defaults(func=handle_threads)

    p_base = sub.add_parser("baseline", help="Record .codex-tasks/000-baseline-git-status.txt & diff-stat.")
    p_base.add_argument("--project", default=".", help="Project root directory.")
    p_base.add_argument("--force", action="store_true", help="Overwrite existing baseline snapshot.")
    p_base.set_defaults(func=handle_baseline)

    p_prep = sub.add_parser("prepare", help="Bundle files, screenshots, and design prompt for Antigravity.")
    p_prep.add_argument("command", help="Design mode: diverge, direction, ui, ux, ui,ux, critique, html, or svg.")
    p_prep.add_argument("task", nargs="?", default="Please complete this design task.", help="Design goal.")
    p_prep.add_argument("-f", "--file", action="append", default=[], help="Context file path.")
    p_prep.add_argument("-i", "--image", action="append", default=[], help="Screenshot or visual reference path.")
    p_prep.add_argument("-o", "--out", help="Output prompt filename or path.")
    p_prep.add_argument("--seed", help="Optional hidden inspiration seed (pass 'auto' to generate a fresh random token).")
    p_prep.add_argument("--project", default=".", help="Workspace root for default .codex-designer/ output.")
    p_prep.add_argument("--max-chars", type=int, default=DEFAULT_MAX_CHARS)
    p_prep.add_argument("--max-image-bytes", type=int, default=DEFAULT_MAX_IMAGE_BYTES)
    p_prep.set_defaults(func=handle_prepare)

    p_val = sub.add_parser("validate", help="Validate HTML or SVG structural integrity.")
    p_val.add_argument("kind", choices=["html", "svg"], help="Artifact type to validate.")
    p_val.add_argument("path", help="Path to HTML or SVG file.")
    p_val.add_argument("--fix-amp", action="store_true", help="Escape bare & to &amp; in SVG before validating.")
    p_val.set_defaults(func=handle_validate)

    p_disp = sub.add_parser("dispatch", help="Write .codex-tasks/ order and queue to local Codex Desktop.")
    p_disp.add_argument("command", help="implement, diverge, direction, ui, ux, ui,ux, critique, html, or svg.")
    p_disp.add_argument("task", help="Task description or confirmed design spec summary.")
    p_disp.add_argument("--project", default=".", help="Project root directory (must match Codex thread cwd).")
    p_disp.add_argument("--thread", help="Target Codex thread ID (auto-selected if unambiguous).")
    p_disp.add_argument("--allow-cwd-mismatch", action="store_true", help="Allow dispatching even if cwd differs.")
    p_disp.add_argument("-f", "--file", action="append", default=[], help="Reference file path.")
    p_disp.add_argument("-i", "--image", action="append", default=[], help="Reference image/screenshot path.")
    p_disp.add_argument("-o", "--out", help="Target artifact path if Codex generates html/svg/markdown.")
    p_disp.add_argument("--task-id", help="Explicit 3-digit task number (e.g. 001).")
    p_disp.add_argument("--name", help="Task slug for .codex-tasks/<id>-<slug>.md.")
    p_disp.add_argument("--round", type=int, default=1, help="Round number (1 = initial, 2-3 = rework).")
    p_disp.add_argument("--allow", action="append", default=[], help="Allowed file/directory to modify.")
    p_disp.add_argument("--verify", action="append", default=[], help="Required verification command.")
    p_disp.add_argument("--max-image-bytes", type=int, default=DEFAULT_MAX_IMAGE_BYTES)
    p_disp.add_argument("--dry-run", action="store_true", help="Generate task order without calling codex queue.")
    p_disp.set_defaults(func=handle_dispatch)

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
