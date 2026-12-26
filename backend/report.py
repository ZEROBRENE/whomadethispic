"""PDF report built with fpdf2 (pure Python, light enough for 4 GB machines)."""

from datetime import datetime

from fpdf import FPDF

COLORS = {"ai_generated": (178, 40, 40), "ai_edited": (170, 100, 0),
          "camera": (20, 120, 80), "inconclusive": (80, 80, 90)}


def _clean(value) -> str:
    """Built-in PDF fonts are Latin-1 only; replace anything else."""
    text = str(value).replace("—", "-").replace("–", "-").replace("’", "'").replace("×", "x")
    return text.encode("latin-1", "replace").decode("latin-1")


def build_pdf(result: dict, detail: str = "full") -> bytes:
    info = result.get("image_info", {})
    verdict = result.get("verdict", {})
    dims = info.get("dimensions", {})
    pdf = FPDF()
    pdf.set_auto_page_break(True, margin=15)
    pdf.add_page()

    def line(text, size=10, style="", color=(0, 0, 0), gap=5.5):
        pdf.set_font("Helvetica", style, size)
        pdf.set_text_color(*color)
        pdf.multi_cell(0, gap, _clean(text), new_x="LMARGIN", new_y="NEXT", wrapmode="CHAR" if len(str(text).split()) == 1 else "WORD")

    def heading(text):
        pdf.ln(4)
        line(text, 12, "B", (0, 0, 128), 7)

    line("WhoMadeThisPic - Forensic Report", 16, "B", (0, 0, 128), 9)
    line(f"Generated {datetime.now():%Y-%m-%d %H:%M}", 9, color=(90, 90, 90))

    heading("Verdict")
    line(verdict.get("label", "Inconclusive"), 15, "B", COLORS.get(verdict.get("code"), (0, 0, 0)), 8)
    line(verdict.get("summary", ""))
    line(f"Evidence strength: {verdict.get('strength', 'None')}")
    for reason in verdict.get("reasons", []):
        line(f"- {reason}")

    heading("Image")
    line(f"File: {info.get('filename', 'N/A')}")
    line(f"Format: {info.get('format', 'N/A')}   Dimensions: {dims.get('width', '?')} x {dims.get('height', '?')}"
         f"   Size: {info.get('size_bytes', 0) / 1024:.1f} KB")

    heading("Content Credentials (C2PA)")
    line(result.get("provenance", {}).get("provenance_summary", "Not checked."))

    if detail == "full":
        heading("Signals")
        for f in result.get("metadata_findings", []) + result.get("forensics", []):
            line(f.get("title", ""), 10, "B")
            line(f.get("explanation", ""), 9, color=(60, 60, 60), gap=4.8)
            pdf.ln(1.5)
        exif = result.get("metadata", {}).get("exif", {})
        if exif:
            heading("EXIF")
            for key, value in list(exif.items())[:60]:
                line(f"{key}: {str(value)[:120]}", 9, gap=4.8)

    pdf.ln(4)
    line("This report lists evidence found in the file. It is not proof of who or what made the image.",
         8, "I", (110, 110, 110), 4.5)
    return bytes(pdf.output())
