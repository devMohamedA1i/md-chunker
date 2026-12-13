"""Structure-aware Markdown chunking with breadcrumbs."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MdChunk:
    text: str
    breadcrumb: tuple[str, ...]
    start_line: int
    end_line: int

    def to_dict(self):
        return {
            "text": self.text,
            "breadcrumb": list(self.breadcrumb),
            "start_line": self.start_line,
            "end_line": self.end_line,
        }


def _blocks(lines):
    blocks = []
    buffer = []
    start = 1
    in_fence = False
    fence_char = ""
    for index, line in enumerate(lines, 1):
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            if not in_fence:
                if buffer:
                    blocks.append((start, index - 1, "\n".join(buffer)))
                    buffer = []
                in_fence = True
                fence_char = stripped[0]
                start = index
                buffer.append(line)
                continue
            if stripped.startswith(fence_char * 3):
                buffer.append(line)
                blocks.append((start, index, "\n".join(buffer)))
                buffer = []
                in_fence = False
                start = index + 1
                continue
        if in_fence:
            buffer.append(line)
            continue
        if re.match(r"^#{1,6}\s+", line):
            if buffer:
                blocks.append((start, index - 1, "\n".join(buffer)))
            buffer = [line]
            start = index
            continue
        if not buffer:
            start = index
        buffer.append(line)
    if buffer:
        blocks.append((start, len(lines), "\n".join(buffer)))
    return blocks


def _update_breadcrumb(stack, heading_line):
    match = re.match(r"^(#{1,6})\s+(.+?)\s*$", heading_line)
    if not match:
        return stack
    level = len(match.group(1))
    title = match.group(2).strip()
    stack = [item for item in stack if item[0] < level]
    stack.append((level, title))
    return stack


def _split_long(text, max_chars):
    if len(text) <= max_chars:
        return [text]
    parts = []
    current = ""
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        if len(current) + len(sentence) + 1 <= max_chars:
            current = f"{current} {sentence}".strip()
        else:
            if current:
                parts.append(current)
            while len(sentence) > max_chars:
                cut = sentence.rfind(" ", 0, max_chars)
                if cut <= 0:
                    cut = max_chars
                parts.append(sentence[:cut])
                sentence = sentence[cut:].strip()
            current = sentence
    if current:
        parts.append(current)
    return parts


def _merge_heading_blocks(blocks):
    merged = []
    index = 0
    while index < len(blocks):
        start, end, block = blocks[index]
        lines = [line for line in block.splitlines() if line.strip()]
        is_heading_only = len(lines) == 1 and re.match(r"^#{1,6}\s+", lines[0])
        if is_heading_only and index + 1 < len(blocks):
            next_start, next_end, next_block = blocks[index + 1]
            merged.append((start, next_end, block.rstrip() + "\n\n" + next_block))
            index += 2
            continue
        merged.append((start, end, block))
        index += 1
    return merged


def chunk_markdown(text, max_chars=2000, overlap_chars=200):
    lines = text.splitlines()
    chunks = []
    stack: list[tuple[int, str]] = []
    for start, end, block in _merge_heading_blocks(_blocks(lines)):
        first = block.splitlines()[0] if block.splitlines() else ""
        if re.match(r"^#{1,6}\s+", first):
            stack = _update_breadcrumb(stack, first)
        breadcrumb = tuple(title for _, title in stack)
        prefix = " > ".join(breadcrumb)
        body = block
        pieces = _split_long(body, max(200, max_chars - len(prefix) - 4))
        for _piece_index, piece in enumerate(pieces):
            chunk_text = (
                f"{prefix}\n\n{piece}".strip() if prefix and not piece.startswith("#") else piece
            )
            if chunk_text:
                chunks.append(MdChunk(chunk_text, breadcrumb, start, end))
    return chunks
