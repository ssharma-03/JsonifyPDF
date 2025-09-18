from typing import Any, Dict, List, Optional

import fitz  # PyMuPDF

from .headings import assign_sections
from .utils import clean_text, make_paragraph_item


class TextExtractor:
    def __init__(self) -> None:
        pass

    def extract_page_items(self, doc: fitz.Document, page_index: int) -> List[Dict[str, Any]]:
        page = doc.load_page(page_index)
        # Get detailed dict with blocks/lines/spans including fonts
        blocks_dict = page.get_text("dict")
        blocks = blocks_dict.get("blocks", [])

        items: List[Dict[str, Any]] = []
        for section, sub_section, block in assign_sections(blocks):
            if block.get("type") == 0:  # text block
                text_lines: List[str] = []
                for line in block.get("lines", []):
                    line_text_parts = [span.get("text", "") for span in line.get("spans", [])]
                    line_text = clean_text("".join(line_text_parts))
                    if line_text:
                        text_lines.append(line_text)
                paragraph = clean_text(" ".join(text_lines))
                if paragraph:
                    items.append(make_paragraph_item(section, sub_section, paragraph))
        return items



