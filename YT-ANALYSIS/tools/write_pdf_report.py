# tools/write_pdf_report.py
"""Generate a PDF report from a list of dict rows.

Dependencies:
- fpdf (install via `pip install fpdf`)

The function expects each dict to contain the same keys, which become table columns.
The generated PDF is saved as `youtube_ai_tools_report.pdf` in the project root.
"""

from fpdf import FPDF
from typing import List, Dict
import os

class PDFReport(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 10, "YouTube AI Tools Discovery Report", ln=True, align="C")
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

def write_rows_to_pdf(rows: List[Dict[str, str]], output_path: str = "youtube_ai_tools_report.pdf") -> None:
    """Create a PDF file with a simple table of *rows*.

    Args:
        rows: List of dictionaries – each dict represents one result row. All dicts must share the same keys.
        output_path: Destination path for the PDF (relative to project root).
    """
    if not rows:
        raise ValueError("No rows provided for PDF generation")

    # Determine column order from the first row
    columns = list(rows[0].keys())
    pdf = PDFReport()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Table header
    pdf.set_font("Helvetica", "B", 10)
    col_width = pdf.w / (len(columns) + 1)  # simple equal width
    for col in columns:
        pdf.cell(col_width, 8, col, border=1, align="C")
    pdf.ln()

    # Table rows
    pdf.set_font("Helvetica", "", 9)
    for row in rows:
        for col in columns:
            txt = str(row.get(col, ""))
            pdf.cell(col_width, 7, txt, border=1)
        pdf.ln()

    # Ensure output directory exists
    out_dir = os.path.dirname(output_path)
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    pdf.output(output_path)
    print(f"✅ PDF report written to {output_path}")
