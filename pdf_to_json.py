import argparse
import json
from pathlib import Path
from typing import Any, Dict
import sys

# Ensure local 'src' is on sys.path for out-of-the-box execution
CURRENT_DIR = Path(__file__).parent
SRC_DIR = CURRENT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from src.jsonify_pdf.pipeline import PdfToJsonPipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="JsonifyPDF: Convert a PDF into a structured JSON with text, tables, and charts."
    )
    parser.add_argument(
        "input_pdf",
        nargs="?",
        default=None,
        help="Path to the input PDF file (defaults to ./input.pdf if present)",
    )
    parser.add_argument(
        "output_json",
        nargs="?",
        default=None,
        help="Path to write the structured JSON output (defaults to ./output.json)",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=None,
        help="Limit processing to the first N pages (useful for quick tests)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    # Allow running with no args by using ./input.pdf if available
    if args.input_pdf is None:
        default_input = CURRENT_DIR / "input.pdf"
        if default_input.exists():
            input_path = default_input
        else:
            print(
                "Input PDF not provided and ./input.pdf not found.\n"
                "Usage: python pdf_to_json.py /path/to/input.pdf [output.json] [--max-pages N]"
            )
            raise SystemExit(2)
    else:
        input_path = Path(args.input_pdf)
    if args.output_json is None:
        output_path = CURRENT_DIR / "output.json"
    else:
        output_path = Path(args.output_json)

    if not input_path.exists():
        raise FileNotFoundError(f"Input PDF not found: {input_path}")

    # Derive assets directory beside the output JSON
    assets_dir = (output_path.parent / (output_path.stem + "_assets")).as_posix()
    pipeline = PdfToJsonPipeline(max_pages=args.max_pages, assets_dir=assets_dir)
    try:
        result: Dict[str, Any] = pipeline.process_pdf(str(input_path))
    except Exception as exc:
        print(f"Error processing PDF: {exc}")
        raise

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        print(f"Error writing JSON: {exc}")
        raise

    print(f"Wrote JSON to {output_path}")
    print(f"Saved figure assets (if any) to: {assets_dir}")


if __name__ == "__main__":
    main()


