"""Metadata extraction for images using Pillow."""

from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
import json
import logging

logger = logging.getLogger(__name__)


def extract_metadata(image_path: str) -> dict:
    """Extract all available metadata from an image file.

    Returns a structured dict with:
    - exif: EXIF tags with human-readable names
    - xmp: XMP packet data if present
    - software: software information if found
    - camera_info: camera-related EXIF fields
    - timestamps: all date/time fields found
    - dimensions: width, height
    - format_info: image format, mode, size
    - missing: list of common fields that are absent
    """
    result = {
        "exif": {},
        "xmp": None,
        "software": None,
        "camera_info": {},
        "timestamps": {},
        "dimensions": {},
        "format_info": {},
        "missing": []
    }

    try:
        with Image.open(image_path) as img:
            result["format_info"] = {
                "format": img.format,
                "mode": img.mode,
                "size": img.size,
                "width": img.width,
                "height": img.height,
            }
            result["dimensions"] = {
                "width": img.width,
                "height": img.height,
                "aspect_ratio": round(img.width / img.height, 4) if img.height > 0 else None,
            }

            # Extract EXIF data (getexif works for JPEG, PNG and WEBP)
            base = img.getexif()
            exif_data = dict(base)
            exif_data.update(base.get_ifd(0x8769))  # camera settings live here
            exif_data.pop(0x8769, None)
            gps_info = base.get_ifd(0x8825)
            exif_data.pop(0x8825, None)

            for tag_id, value in exif_data.items():
                name = str(TAGS.get(tag_id, tag_id))
                result["exif"][name] = "<binary data>" if isinstance(value, bytes) else str(value)[:500]
            if gps_info:
                result["exif"]["GPSInfo"] = {str(GPSTAGS.get(k, k)): str(v) for k, v in gps_info.items()}

            result["software"] = result["exif"].get("Software")
            for field in ["Make", "Model", "LensModel", "FNumber", "ExposureTime", "ISOSpeedRatings"]:
                if field in result["exif"]:
                    result["camera_info"][field] = result["exif"][field]
            for field in ["DateTime", "DateTimeOriginal", "DateTimeDigitized"]:
                if field in result["exif"]:
                    result["timestamps"][field] = result["exif"][field]

            # XMP data
            try:
                xmp_data = img.info.get("xml:com.adobe.xmp")
                if xmp_data:
                    result["xmp"] = xmp_data[:5000]  # Limit size
            except Exception:
                pass

            # Also check for XMP in info dict
            for key in img.info:
                if "xmp" in key.lower() or "adobe" in key.lower():
                    if key != "xml:com.adobe.xmp":
                        value = img.info[key]
                        if isinstance(value, bytes):
                            value = value.decode("utf-8", "replace")
                        result["xmp"] = str(value)[:5000]

    except Exception as e:
        logger.error(f"Metadata extraction failed: {e}")
        result["error"] = str(e)

    return result


def check_metadata_consistency(metadata: dict) -> list:
    """Check for metadata inconsistencies that may indicate editing or manipulation.

    Returns a list of finding dicts with title, evidence, explanation, confidence, limitations.
    """
    findings = []

    exif = metadata.get("exif", {})
    software = metadata.get("software")
    format_info = metadata.get("format_info", {})

    # Missing metadata
    if not exif:
        findings.append({
            "title": "No EXIF metadata found",
            "evidence": "EXIF tag container is empty or absent",
            "explanation": "The image contains no Exchangeable Image File Format metadata. "
                         "This is normal for many images (screenshots, web-downloaded images, "
                         "images stripped by social media platforms) and is NOT evidence of AI generation.",
            "confidence": "low",
            "limitations": "Absence of metadata alone cannot indicate AI generation or manipulation."
        })

    # Software signature check
    if software:
        findings.append({
            "title": f"Software signature detected: {software}",
            "evidence": f"EXIF Software tag contains: {software}",
            "explanation": "The image was processed or created by the software listed in the "
                         "EXIF Software tag. This is normal metadata and not evidence of manipulation.",
            "confidence": "informational",
            "limitations": "Software signatures can be removed or spoofed."
        })
    else:
        findings.append({
            "title": "No software signature in metadata",
            "evidence": "EXIF Software tag is absent",
            "explanation": "No software information was recorded in the image metadata. "
                         "This is common and does not indicate AI generation.",
            "confidence": "low",
            "limitations": "Absence of software info is not evidence of AI generation."
        })

    # Timestamp consistency
    timestamps = metadata.get("timestamps", {})
    if not timestamps:
        findings.append({
            "title": "No timestamp metadata",
            "evidence": "No DateTime, DateTimeOriginal, or DateTimeDigitized fields found",
            "explanation": "No capture or modification timestamps were found in the image metadata.",
            "confidence": "low",
            "limitations": "Missing timestamps are not evidence of AI generation."
        })

    return findings


__all__ = ["extract_metadata", "check_metadata_consistency"]
