
"""Parse the employee handbook into section-aware policy records."""

from __future__ import annotations

import re
from typing import Any


SECTION_HEADING = re.compile(
    r"^(?:\d+(?:\.\d+)?|[A-Z]\.\d+)\s+.+$"
)


def parse_handbook(markdown: str) -> list[dict[str, Any]]:
    """Extract numbered third-level headings and their content.

    Appendix A sections are retained for historical reference but marked
    as non-current so they can be excluded from current-policy retrieval.
    """
    sections: list[dict[str, Any]] = []

    current_section: dict[str, Any] | None = None
    content_lines: list[str] = []
    parent_heading = ""
    in_superseded_appendix = False

    def save_current_section() -> None:
        if current_section is not None:
            current_section["content"] = "\n".join(content_lines).strip()
            sections.append(current_section)

    for line in markdown.splitlines():
        # A level-two heading marks a new chapter or appendix.
        if line.startswith("## "):
            save_current_section()
            current_section = None
            content_lines = []

            parent_heading = line[3:].strip()
            in_superseded_appendix = bool(
                     re.match(r"^Appendix\s+A\b", parent_heading, re.IGNORECASE))
            continue

        # A level-three heading represents an individual policy section.
        if line.startswith("### "):
            save_current_section()
            current_section = None
            content_lines = []

            heading = line[4:].strip()

            if SECTION_HEADING.match(heading):
                section_number = heading.split(maxsplit=1)[0]

                current_section = {
                    "section": heading,
                    "section_number": section_number,
                    "title": heading[len(section_number):].strip(),
                    "parent_heading": parent_heading,
                    "is_current": not in_superseded_appendix,
                    "status": (
                        "superseded"
                        if in_superseded_appendix
                        else "current"
                    ),
                }
            continue

        if current_section is not None:
            content_lines.append(line)

    save_current_section()

    return sections



def _split_long_text(text: str, max_chars: int) -> list[str]:
    """Split long prose into sentence-sized pieces."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())

    pieces = []
    current = ""

    for sentence in sentences:
        if len(sentence) > max_chars:
            # Handle an unusually long sentence without losing words.
            words = sentence.split()
            for word in words:
                if current and len(current) + len(word) + 1 > max_chars:
                    pieces.append(current)
                    current = ""
                current = f"{current} {word}".strip()
            continue

        if current and len(current) + len(sentence) + 1 > max_chars:
            pieces.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()

    if current:
        pieces.append(current)

    return pieces


def create_chunks(
    sections: list[dict],
    max_chars: int = 1000
) -> list[dict]:
    """Create chunks while preserving section information."""

    chunks = []

    for section in sections:
        content = section["content"]

        if not content.strip():
            continue

        # Split content into paragraphs or blocks.
        blocks = [
            block.strip()
            for block in re.split(r"\n\s*\n", content)
            if block.strip()
        ]

        # Keep Markdown tables together.
        prepared_blocks = []
        for block in blocks:
            if block.startswith("|"):
                prepared_blocks.append(block)
            elif len(block) > max_chars:
                prepared_blocks.extend(
                    _split_long_text(block, max_chars)
                )
            else:
                prepared_blocks.append(block)

        current_text = ""

        for block in prepared_blocks:
            candidate = (
                f"{current_text}\n\n{block}"
                if current_text else block
            )

            if current_text and len(candidate) > max_chars:
                chunks.append({
                    **{
                        key: section[key]
                        for key in section
                        if key != "content"
                    },
                    "chunk_id": len(chunks),
                    "content": current_text,
                    "text": f"{section['section']}\n{current_text}",
                })
                current_text = block
            else:
                current_text = candidate

        if current_text:
            chunks.append({
                **{
                    key: section[key]
                    for key in section
                    if key != "content"
                },
                "chunk_id": len(chunks),
                "content": current_text,
                "text": f"{section['section']}\n{current_text}",
            })

    return chunks
