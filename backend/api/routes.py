"""FastAPI routes for WhoMadeThisPic."""

import os
import shutil
import uuid
import logging
import io
from typing import Optional
from pathlib import Path
from PIL import Image
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, Response
from fpdf import FPDF

from metadata.extract import extract_metadata, check_metadata_consistency
from forensic.analysis import run_forensic_checks, check_file_structure
from provenance.verify import verify_c2pa
from ml.detector import detector

logger = logging.getLogger(__name__)

router = APIRouter()

UPLOAD_DIR = Path("temp_uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
MAX_DIMENSION = 10000  # pixels


def validate_file(file: UploadFile) -> str:
    """Validate uploaded file. Returns sanitized safe filename."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    # Sanitize filename
    safe_name = "".join(c for c in file.filename if c.isalnum() or c in "._-")
    if not safe_name:
        safe_name = "image"

    ext = Path(safe_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Supported: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    return safe_name


@router.post("/analyze")
async def analyze_image(file: UploadFile = File(...)):
    """Full analysis endpoint: metadata, forensics, C2PA, optional ML."""
    safe_name = validate_file(file)

    # Check file size
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large: {file_size / (1024*1024):.1f} MB (max 50 MB)"
        )

    # Save to temp file
    file_id = str(uuid.uuid4())
    ext = Path(safe_name).suffix.lower()
    temp_path = UPLOAD_DIR / f"{file_id}{ext}"

    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Validate it's actually a readable image
        structure = check_file_structure(str(temp_path))
        if not structure["valid"]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid or corrupted image file: {', '.join(structure['issues'])}"
            )

        # Dimension check
        with Image.open(temp_path) as img:
            if img.width > MAX_DIMENSION or img.height > MAX_DIMENSION:
                raise HTTPException(
                    status_code=400,
                    detail=f"Image dimensions too large: {img.width}x{img.height} "
                           f"(max {MAX_DIMENSION}x{MAX_DIMENSION})"
                )

        # Run all analyses
        metadata = extract_metadata(str(temp_path))
        metadata_findings = check_metadata_consistency(metadata)
        forensics = run_forensic_checks(str(temp_path))
        provenance = verify_c2pa(str(temp_path))
        ml_result = detector.detect(str(temp_path))

        result = {
            "image_info": {
                "filename": file.filename,
                "id": file_id,
                "size_bytes": file_size,
                "format": structure["format"],
                "dimensions": metadata.get("dimensions", {}),
            },
            "metadata": metadata,
            "metadata_findings": metadata_findings,
            "forensics": forensics,
            "provenance": provenance,
            "ml_detection": ml_result,
        }

        return JSONResponse(content=result)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
    finally:
        # Clean up temp file
        if temp_path.exists():
            try:
                temp_path.unlink()
            except Exception as e:
                logger.warning(f"Temp file cleanup failed: {e}")


@router.post("/export/pdf")
async def export_pdf(payload: dict):
    """Generate a PDF report from analysis results using fpdf2 (low RAM)."""
    try:
        result = payload.get("result", {})
        ai_score = payload.get("ai_score", 0)
        verdict = payload.get("verdict", "low")

        image_info = result.get("image_info", {})
        findings = result.get("metadata_findings", []) + result.get("forensics", [])
        provenance = result.get("provenance", {})

        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, "WhoMadeThisPic - Forensic Report", ln=True, align="C")
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 6, f"Generated: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align="C")
        pdf.ln(4)

        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Image Information", ln=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 6, f"Filename: {image_info.get('filename', 'N/A')}", ln=True)
        pdf.cell(0, 6, f"Format: {image_info.get('format', 'N/A')}", ln=True)
        dims = image_info.get("dimensions", {})
        pdf.cell(0, 6, f"Dimensions: {dims.get('width', '?')} x {dims.get('height', '?')}", ln=True)
        pdf.cell(0, 6, f"Size: {image_info.get('size_bytes', 0) / 1024:.1f} KB", ln=True)
        pdf.ln(4)

        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "AI Detection Verdict", ln=True)
        pdf.set_font("Helvetica", "B", 14)
        color_map = {"low": (44, 140, 102), "medium": (245, 158, 11), "high": (205, 66, 57)}
        r, g, b = color_map.get(verdict, (100, 100, 100))
        pdf.set_text_color(r, g, b)
        pdf.cell(0, 8, f"{ai_score}% AI Likelihood - {verdict.upper()}", ln=True)
        pdf.set_text_color(0, 0, 0)
        pdf.ln(4)

        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Detection Signals", ln=True)
        pdf.set_font("Helvetica", "", 10)
        for f in findings:
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(0, 6, f"- {f.get('title', '')}", ln=True)
            pdf.set_font("Helvetica", "", 9)
            pdf.multi_cell(0, 5, f"  {f.get('explanation', '')}")
            pdf.cell(0, 5, f"  Confidence: {f.get('confidence', 'n/a')}", ln=True)
            pdf.ln(2)

        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Provenance & C2PA", ln=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 6, provenance.get("provenance_summary", "No credentials found."))

        pdf_bytes = pdf.output(dest="S")
        if isinstance(pdf_bytes, str):
            pdf_bytes = pdf_bytes.encode("latin-1")
        return Response(content=pdf_bytes, media_type="application/pdf",
                       headers={"Content-Disposition": "attachment; filename=whomadethispic_report.pdf"})

    except Exception as e:
        logger.error(f"PDF export error: {e}")
        raise HTTPException(status_code=500, detail=f"PDF export failed: {str(e)}")

@router.get("/health")
async def health():
    return {
        "status": "ok",
        "ml_available": detector.is_available(),
    }


@router.get("/ml/status")
async def ml_status():
    """Return ML detector status."""
    return {
        "available": detector.is_available(),
        "model_name": detector.model_name,
        "model_version": detector.model_version,
        "message": "AI detection is optional. Install a compatible model to enable it.",
    }
