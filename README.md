## JsonifyPDF

Convert any PDF into a structured JSON capturing paragraphs, tables, and charts/images with page-level hierarchy and basic section detection.

### Features
- Extracts text paragraphs with heuristic section/subsection detection (font size/bold).
- Extracts tables using Camelot (lattice and stream modes).
- Detects figures/charts via simple computer vision heuristics and optional OCR via Tesseract.
- Outputs clean, hierarchical JSON per page.

### Requirements
- Python 3.9+
- System dependencies for some libraries:
  - Java Runtime (for `tabula-py`, optional here but listed)
  - Tk/Ghostscript/Poppler may be required by Camelot depending on the OS
  - Tesseract OCR binary if you want OCR for images (install via your package manager)

### Install
```bash
pip install -r requirements.txt
```

If you want OCR for images, ensure Tesseract is installed and on PATH. For Linux:
```bash
sudo apt-get update && sudo apt-get install -y tesseract-ocr
```

### Usage
```bash
python pdf_to_json.py input.pdf            # writes to ./output.json
```

Optionally specify output and/or limit to first N pages:
```bash
python pdf_to_json.py input.pdf custom_output.json --max-pages 2
```

### Figures/Charts Assets
- Detected figures/charts are saved as PNG files into an assets directory next to the output JSON.
- Example: for `output.json`, images go to `output_assets/` and JSON entries include a `"file"` path referencing each saved image.

### Output Format
Example (truncated):
```json
{
  "pages": [
    {
      "page_number": 1,
      "content": [
        {
          "type": "paragraph",
          "section": "Introduction",
          "sub_section": "Background",
          "text": "Extracted paragraph text..."
        },
        {
          "type": "table",
          "section": "Financial Data",
          "table_data": [
            ["Year", "Revenue", "Profit"],
            ["2022", "$10M", "$2M"]
          ]
        },
        {
          "type": "chart",
          "section": "Performance Overview",
          "description": "Bar chart showing yearly growth...",
          "chart_data": [
            ["2022", "$10M"],
            ["2023", "$12M"]
          ]
        }
      ]
    }
  ]
}
```

### Notes
- Section detection is heuristic and may vary by document. You can improve it by customizing `src/jsonify_pdf/headings.py`.
- Table extraction quality depends on the PDF. Camelot tries both `lattice` and `stream` modes to maximize detection.
- Image/chart detection uses simple CV heuristics and optional OCR via `pytesseract`.

### Project Structure
```
JsonifyPDF/
  pdf_to_json.py            # CLI entry
  requirements.txt
  README.md
  src/
    jsonify_pdf/
      __init__.py
      pipeline.py
      utils.py
      headings.py
      text_extractor.py
      table_extractor.py
      image_extractor.py
```



