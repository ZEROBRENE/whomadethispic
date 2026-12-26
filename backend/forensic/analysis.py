"""Advanced image forensics: JPEG compression and dimension validation."""

from PIL import Image
import logging
import os

logger = logging.getLogger(__name__)


def run_forensic_checks(image_path: str) -> list:
    """Run lightweight forensic checks on an image."""
    findings = []
    try:
        with Image.open(image_path) as img:
            width, height = img.size
            fmt = img.format
            file_size = os.path.getsize(image_path)

            # 1. JPEG Compression Analysis
            if fmt in ("JPEG", "JPG"):
                q_tables = getattr(img, "quantization", None)
                if q_tables:
                    findings.append({
                        "title": "JPEG Quantization Tables Detected",
                        "evidence": f"Found {len(q_tables)} quantization tables",
                        "explanation": "Standard JPEG images contain quantization tables. "
                                     "Inconsistencies here can indicate re-saving or editing.",
                        "confidence": "informational",
                        "limitations": "Many editing tools use standard tables."
                    })

            # 2. Dimension Consistency
            exif = img.getexif()
            if exif:
                # 0x0100 is ImageWidth, 0x0101 is ImageLength
                exif_w = exif.get(0x0100)
                exif_h = exif.get(0x0101)
                if exif_w and exif_h and (exif_w != width or exif_h != height):
                    findings.append({
                        "title": "Dimension Mismatch",
                        "evidence": f"Actual: {width}x{height}, EXIF: {exif_w}x{exif_h}",
                        "explanation": "The pixel dimensions do not match the dimensions reported in metadata. "
                                     "This strongly suggests the image was cropped or resized.",
                        "confidence": "high",
                        "limitations": "Some software updates metadata correctly, others do not."
                    })

            # 3. Aspect Ratio Check
            aspect = round(width / height, 4) if height > 0 else 0
            # Check for common camera aspect ratios (4:3, 3:2, 16:9)
            common_aspects = {1.3333: "4:3", 1.5: "3:2", 1.7778: "16:9", 1.0: "1:1"}
            matched_aspect = "custom"
            for a, label in common_aspects.items():
                if abs(aspect - a) < 0.01:
                    matched_aspect = label
                    break

            findings.append({
                "title": f"Aspect Ratio: {matched_aspect}",
                "evidence": f"{width}:{height} (decimal {aspect})",
                "explanation": f"The image has a {matched_aspect} aspect ratio. "
                             "Standard camera ratios are 4:3 or 3:2.",
                "confidence": "informational",
                "limitations": "Aspect ratio is easily changed."
            })

    except Exception as e:
        logger.error(f"Forensics failed: {e}")

    return findings


def check_file_structure(image_path: str) -> dict:
    """Basic file structure validation."""
    result = {"valid": False, "format": None, "size_bytes": 0, "issues": []}
    try:
        result["size_bytes"] = os.path.getsize(image_path)
        with Image.open(image_path) as img:
            img.verify()
            result["valid"] = True
            result["format"] = img.format
    except Exception as e:
        result["issues"].append(str(e))
    return result
