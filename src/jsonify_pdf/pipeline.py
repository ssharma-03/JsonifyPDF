from typing import Any, Dict, List, Optional

import fitz  # PyMuPDF

from .table_extractor import TableExtractor
from .text_extractor import TextExtractor
from .image_extractor import ImageExtractor
from .utils import make_page_object, make_table_item


class PdfToJsonPipeline:
    def __init__(
        self,
        max_pages: Optional[int] = None,
        enable_ocr: bool = True,
        assets_dir: Optional[str] = None,
    ) -> None:
        self.max_pages = max_pages
        self.text_extractor = TextExtractor()
        self.table_extractor = TableExtractor()
        self.image_extractor = ImageExtractor(ocr=enable_ocr, assets_dir=assets_dir)

    def process_pdf(self, pdf_path: str) -> Dict[str, Any]:
        doc = fitz.open(pdf_path)
        num_pages = len(doc)
        if self.max_pages is not None:
            num_pages = min(num_pages, self.max_pages)

        # Pre-extract tables for all pages
        page_to_tables = self.table_extractor.extract_tables_by_page(pdf_path)

        pages: List[Dict[str, Any]] = []
        for page_index in range(num_pages):
            page_obj = make_page_object(page_number=page_index + 1)

            # Text paragraphs with sections/subsections
            text_items = self.text_extractor.extract_page_items(doc, page_index)
            page_obj["content"].extend(text_items)

            # Tables
            for table_rows in page_to_tables.get(page_index, []):
                page_obj["content"].append(make_table_item(section=None, rows=table_rows))

            # Images/Charts (heuristic)
            image_items = self.image_extractor.extract_page_items(doc, page_index)
            page_obj["content"].extend(image_items)

            pages.append(page_obj)

        return {"pages": pages}


