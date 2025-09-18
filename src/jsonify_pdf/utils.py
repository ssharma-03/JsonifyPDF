from typing import Any, Dict, List, Optional


def clean_text(text: str) -> str:
    """Normalize whitespace and strip artifacts."""
    if text is None:
        return ""
    # Replace non-breaking spaces and normalize whitespace
    cleaned = (
        text.replace("\xa0", " ")
        .replace("\u200b", "")
        .replace("\u2011", "-")
        .strip()
    )
    # Collapse repeated whitespace
    parts = cleaned.split()
    return " ".join(parts)


def make_page_object(page_number: int) -> Dict[str, Any]:
    return {"page_number": page_number, "content": []}


def make_paragraph_item(section: Optional[str], sub_section: Optional[str], text: str) -> Dict[str, Any]:
    return {
        "type": "paragraph",
        "section": section,
        "sub_section": sub_section,
        "text": clean_text(text),
    }


def make_table_item(section: Optional[str], rows: List[List[str]]) -> Dict[str, Any]:
    return {
        "type": "table",
        "section": section,
        "table_data": rows,
    }


def make_chart_item(
    section: Optional[str],
    description: str,
    chart_data: Optional[List[List[str]]] = None,
    file_path: Optional[str] = None,
) -> Dict[str, Any]:
    return {
        "type": "chart",
        "section": section,
        "description": clean_text(description),
        "chart_data": chart_data or [],
        "file": file_path,
    }


