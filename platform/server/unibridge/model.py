"""The one shape every input becomes.

Whatever comes in (a PowerPoint, a Word file, a PDF, a lecture transcript, pasted text), the readers turn it
into a Document: sections (a slide, a chapter) made of blocks (a heading, a paragraph, a list, a table, a
picture). Everything after that - adapting, checking, rendering - only ever sees this shape. That is what lets
us add a new input format or a new profile without touching the rest.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Literal

BlockKind = Literal["heading", "paragraph", "list", "table", "image", "notes"]


@dataclass
class Block:
    kind: BlockKind
    text: str = ""                       # heading / paragraph / notes text
    level: int = 2                       # heading level (1-6)
    items: list[str] = field(default_factory=list)       # list items
    ordered: bool = False                # numbered list?
    rows: list[list[str]] = field(default_factory=list)  # table cells, first row = header
    image: str = ""                      # data: URI of the picture
    alt: str = ""                        # description of the picture
    alt_status: Literal["author", "draft", "missing", "decorative"] = "missing"
    literal: bool = False                # formula or code: never rewritten, shown exactly, in monospace

    # Filled in by the adapter. The original is never thrown away: the reader can always open it.
    adapted_text: str = ""
    adapted_items: list[str] = field(default_factory=list)
    adapt_status: Literal["", "ai", "rules", "kept", "skipped"] = ""
    adapt_note: str = ""                 # why the original was kept, what a guard caught, ...

    def plain(self) -> str:
        """All the words of the block as plain text (for checks, speech and the language model)."""
        if self.kind == "list":
            return "\n".join(self.items)
        if self.kind == "table":
            return "\n".join(" | ".join(r) for r in self.rows)
        if self.kind == "image":
            return self.alt
        return self.text


@dataclass
class Section:
    title: str = ""
    blocks: list[Block] = field(default_factory=list)
    # Filled in by the adapter for profiles that want them.
    summary: list[str] = field(default_factory=list)          # 2-3 key points (ADHD, easy-read)
    glossary: list[tuple[str, str]] = field(default_factory=list)  # (term, simple explanation)


@dataclass
class Document:
    title: str
    source_name: str
    source_type: str                     # pptx, docx, pdf, text, transcript, markdown
    sections: list[Section] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)  # things the reader should know (e.g. scanned PDF)
    reader: str = ""                     # which reader built it ("python-pptx", "docling", ...)

    def blocks(self):
        for s in self.sections:
            yield from s.blocks

    def to_dict(self) -> dict:
        return asdict(self)

    def word_count(self) -> int:
        return sum(len(b.plain().split()) for b in self.blocks())
