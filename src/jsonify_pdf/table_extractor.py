from typing import Any, Dict, List

import camelot
import pandas as pd
import fitz  # PyMuPDF

try:
    import tabula  # type: ignore
except Exception:  # pragma: no cover - optional dependency at runtime
    tabula = None  # fallback only if available


class TableExtractor:
    def __init__(self) -> None:
        pass

    def extract_tables_by_page(self, pdf_path: str) -> Dict[int, List[List[str]]]:
        """Return mapping: page_index -> list of tables (as list-of-rows)."""
        page_to_tables: Dict[int, List[List[str]]] = {}

        # Try both lattice and stream to maximize detection
        for flavor in ("lattice", "stream"):
            try:
                tables = camelot.read_pdf(
                    pdf_path,
                    pages="all",
                    flavor=flavor,
                    strip_text="\n",
                )
            except Exception:
                continue

            for t in tables:
                try:
                    df: pd.DataFrame = t.df
                except Exception:
                    continue
                # Normalize to strings and strip
                normalized = (
                    df.fillna("")
                    .astype(str)
                    .applymap(lambda x: x.replace("\xa0", " ").strip())
                )
                rows: List[List[str]] = normalized.values.tolist()

                # Camelot uses 1-based page numbers
                page_index = int(t.page) - 1
                page_to_tables.setdefault(page_index, []).append(rows)

        # Fallback with tabula-py per page when Camelot yields nothing
        if not page_to_tables and tabula is not None:
            try:
                doc = fitz.open(pdf_path)
                num_pages = len(doc)
            except Exception:
                num_pages = 0

            for page_index in range(num_pages):
                page_no = page_index + 1
                try:
                    dfs = tabula.read_pdf(
                        pdf_path,
                        pages=str(page_no),
                        multiple_tables=True,
                        lattice=True,
                    )
                except Exception:
                    dfs = []
                if not dfs:
                    try:
                        dfs = tabula.read_pdf(
                            pdf_path,
                            pages=str(page_no),
                            multiple_tables=True,
                            stream=True,
                        )
                    except Exception:
                        dfs = []

                for df in dfs or []:
                    try:
                        normalized = (
                            df.fillna("")
                            .astype(str)
                            .applymap(lambda x: x.replace("\xa0", " ").strip())
                        )
                        rows: List[List[str]] = normalized.values.tolist()
                        if rows:
                            page_to_tables.setdefault(page_index, []).append(rows)
                    except Exception:
                        continue

        return page_to_tables


