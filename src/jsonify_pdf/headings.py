from dataclasses import dataclass
from typing import List, Optional, Tuple

from .utils import clean_text


@dataclass
class Heading:
    text: str
    level: int  # 1 for section, 2 for subsection, etc.


def detect_headings_from_spans(spans: List[dict]) -> List[Heading]:
    """Heuristic: infer headings by larger font sizes and bold flags.

    Expects a list of spans with keys: text, size (float), flags (int) following PyMuPDF semantics.
    """
    if not spans:
        return []

    sizes = [s.get("size", 0) for s in spans if s.get("text")]
    if not sizes:
        return []

    # Determine thresholds
    max_size = max(sizes)
    median_size = sorted(sizes)[len(sizes) // 2]
    headings: List[Heading] = []

    for span in spans:
        text = clean_text(span.get("text", ""))
        if not text:
            continue
        size = float(span.get("size", 0))
        flags = int(span.get("flags", 0))
        is_bold = bool(flags & 2)  # PyMuPDF: bold flag bit

        # Level 1: significantly larger than median or very bold and large
        if size >= max(median_size + 2, max_size - 1) or (is_bold and size >= median_size + 1):
            headings.append(Heading(text=text, level=1))
        # Level 2: slightly larger than median or bold
        elif size >= median_size + 0.5 or is_bold:
            headings.append(Heading(text=text, level=2))

    # Deduplicate consecutive identical headings
    deduped: List[Heading] = []
    for h in headings:
        if not deduped or deduped[-1].text != h.text:
            deduped.append(h)
    return deduped


def assign_sections(
    blocks: List[dict],
) -> List[Tuple[Optional[str], Optional[str], dict]]:
    """Assign section/subsection to each text block.

    Returns list of tuples: (section, sub_section, block)
    """
    current_section: Optional[str] = None
    current_subsection: Optional[str] = None
    annotated: List[Tuple[Optional[str], Optional[str], dict]] = []

    for block in blocks:
        block_spans = []
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                block_spans.append(span)

        headings = detect_headings_from_spans(block_spans)
        if headings:
            # Prefer the first heading in the block
            h = headings[0]
            if h.level == 1:
                current_section = h.text
                current_subsection = None
            elif h.level == 2:
                current_subsection = h.text
            annotated.append((current_section, current_subsection, block))
            continue

        annotated.append((current_section, current_subsection, block))

    return annotated



