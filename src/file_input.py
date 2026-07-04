"""Resolve file references in user input.

Supports two patterns:
  @path/to/file.md   — inline reference within text
  /absolute/path.txt — standalone absolute path as the entire input

File content is read and injected into the message so the LLM can
review long-form answers (e.g. system design write-ups).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_FILE_REF_PATTERN = re.compile(r"@([\w./_~-]+(?:\.[\w]+))")

MAX_FILE_SIZE_BYTES = 100_000  # ~100 KB — generous limit for design docs


@dataclass(frozen=True)
class FileAttachment:
    path: str
    size_bytes: int


def resolve_file_references(user_input: str) -> tuple[str, list[FileAttachment]]:
    """Replace @filepath tokens with file contents and return metadata.

    Returns:
        (resolved_text, list_of_attached_files)
    """
    attachments: list[FileAttachment] = []

    stripped = user_input.strip()
    if _looks_like_bare_filepath(stripped):
        content, att = _read_and_format(stripped)
        if att is not None:
            attachments.append(att)
            return content, attachments
        # Not a valid file — fall through to treat as normal text.

    def _replacer(match: re.Match) -> str:
        raw_path = match.group(1)
        content, att = _read_and_format(raw_path)
        if att is not None:
            attachments.append(att)
        return content

    resolved = _FILE_REF_PATTERN.sub(_replacer, user_input)
    return resolved, attachments


def read_file(path_str: str) -> tuple[str | None, str | None]:
    """Read a file and return (content, error).

    Used by the LLM tool handler as well.
    """
    path = Path(path_str).expanduser().resolve()

    if not path.is_file():
        return None, f"File not found: {path}"

    size = path.stat().st_size
    if size > MAX_FILE_SIZE_BYTES:
        return None, f"File too large ({size:,} bytes). Max allowed: {MAX_FILE_SIZE_BYTES:,} bytes."

    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None, f"Cannot read binary file: {path}"
    except OSError as e:
        return None, f"Read error: {e}"

    return content, None


def _read_and_format(raw_path: str) -> tuple[str, FileAttachment | None]:
    """Try to read a file; return formatted content and attachment metadata."""
    content, error = read_file(raw_path)
    if error is not None:
        return f"[File error: {error}]", None

    path = Path(raw_path).expanduser().resolve()
    suffix = path.suffix.lstrip(".")
    label = f"📎 {path.name}"
    formatted = f"\n\n--- {label} ---\n```{suffix}\n{content}\n```\n---\n\n"
    return formatted, FileAttachment(path=str(path), size_bytes=len(content.encode()))


def _looks_like_bare_filepath(text: str) -> bool:
    """Heuristic: is this entire input just a file path?"""
    if "\n" in text or len(text) > 300:
        return False
    if text.startswith(("/", "~/", "./", "../")):
        return Path(text).expanduser().resolve().is_file()
    return False
