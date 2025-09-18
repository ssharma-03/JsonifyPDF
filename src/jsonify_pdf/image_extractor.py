from typing import Any, Dict, List, Optional

import io

import cv2
import fitz  # PyMuPDF
import numpy as np
import pytesseract

from .utils import clean_text, make_chart_item


class ImageExtractor:
    def __init__(self, ocr: bool = True, assets_dir: Optional[str] = None) -> None:
        self.ocr = ocr
        self.assets_dir = assets_dir

    def _image_to_np(self, image_bytes: bytes) -> np.ndarray:
        data = np.frombuffer(image_bytes, dtype=np.uint8)
        img = cv2.imdecode(data, cv2.IMREAD_COLOR)
        return img

    def _is_likely_chart(self, img: np.ndarray) -> bool:
        if img is None:
            return False
        h, w = img.shape[:2]
        if w == 0 or h == 0:
            return False
        # Heuristics: presence of long axes-like lines or many straight edges
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=80, minLineLength=min(w, h) // 3, maxLineGap=10)
        return lines is not None and len(lines) >= 2

    def _ocr_description(self, img: np.ndarray) -> str:
        if not self.ocr:
            return ""
        try:
            text = pytesseract.image_to_string(img)
            return clean_text(text)
        except Exception:
            return ""

    def extract_page_items(self, doc: fitz.Document, page_index: int) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        page = doc.load_page(page_index)
        images = page.get_images(full=True)
        for img_info in images:
            xref = img_info[0]
            try:
                base_image = doc.extract_image(xref)
                image_bytes: bytes = base_image["image"]
            except Exception:
                continue

            np_img = self._image_to_np(image_bytes)
            is_chart = self._is_likely_chart(np_img)
            description = "Chart or figure detected" if is_chart else "Figure detected"
            ocr_text = self._ocr_description(np_img)
            if ocr_text:
                description = f"{description}. OCR: {ocr_text[:200]}"

            saved_path: Optional[str] = None
            if self.assets_dir:
                try:
                    import os
                    os.makedirs(self.assets_dir, exist_ok=True)
                    file_name = f"page{page_index + 1}_img{xref}.png"
                    file_path = os.path.join(self.assets_dir, file_name)
                    # Save using cv2
                    cv2.imwrite(file_path, np_img)
                    saved_path = file_path
                except Exception:
                    saved_path = None

            items.append(
                make_chart_item(
                    section=None,
                    description=description,
                    chart_data=[],
                    file_path=saved_path,
                )
            )

        return items


