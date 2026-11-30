"""Portable input inspection and HTML/SVG checks for Codex Designer.

These checks validate file structure only; they do not perform browser testing
or prove that a supplied image came from a running application.
"""


from __future__ import annotations


import argparse
import os
import pathlib
import re
import struct
import sys
import xml.etree.ElementTree as ET
from typing import Iterable


DEFAULT_MAX_CHARS = 260_000


DEFAULT_MAX_IMAGE_BYTES = 8_000_000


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


def resolve_input_path(path_text: str) -> pathlib.Path:
    """Resolve user path or file:// URI into a pathlib.Path."""
    cleaned = path_text.strip()
    if cleaned.lower().startswith("file:///"):
        cleaned = cleaned[8:] if os.name == "nt" else cleaned[7:]
    elif cleaned.lower().startswith("file://"):
        cleaned = cleaned[7:]
    return pathlib.Path(cleaned).expanduser()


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


def strip_code_fence(content: str) -> str:
    """Strip an outer Markdown fenced block if wrapped."""
    stripped = content.strip()
    match = re.fullmatch(r"```(?:[A-Za-z0-9_-]+)?\s*\n([\s\S]*?)\n```", stripped)
    return match.group(1).strip() if match else stripped


def escape_bare_xml_ampersands(content: str) -> str:
    """Escape bare ampersands without changing literal XML sections."""
    return re.sub(
        r"<!\[CDATA\[[\s\S]*?\]\]>|<!--[\s\S]*?-->|<\?[\s\S]*?\?>|"
        r"&(?!#\d+;|#x[0-9A-Fa-f]+;|[A-Za-z][A-Za-z0-9._:-]*;)",
        lambda match: "&amp;" if match.group() == "&" else match.group(),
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
    if root.tag not in {"svg", "{http://www.w3.org/2000/svg}svg"}:
        fail(
            "invalid_generated_output",
            "XML root element is not <svg> in the SVG namespace (or no namespace).",
            "Use an exact <svg> root with xmlns=\"http://www.w3.org/2000/svg\" or no namespace.",
        )
    return stripped + "\n"
