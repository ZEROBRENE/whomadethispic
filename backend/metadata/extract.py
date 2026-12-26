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

            # Extract EXIF data
            exif_data = img._getexif()
            if exif_data:
                for tag_id, value in exif_data.items():
                    tag_name = TAGS.get(tag_id, tag_id)
                    try:
                        result["exif"][str(tag_name)] = str(value)
                    except Exception:
                        result["exif"][str(tag_name)] = "<binary data>"

                # GPS info
                gps_info = exif_data.get(34853)  # GPSInfo tag
                if gps_info:
                    gps_decoded = {}
                    for key, val in gps_info.items():
                        gps_decoded[GPSTAGS.get(key, key)] = str(val)
                    result["exif"]["GPSInfo"] = gps_decoded

                # Software
                software = exif_data.get(305)  # Software tag
                if software:
                    result["software"] = str(software)

                # Camera info
                camera_fields = ["Make", "Model", "LensModel", "FNumber", "ExposureTime", "ISOSpeedRatings"]
                for field in camera_fields:
                    for tag_id, tag_name in TAGS.items():
                        if tag_name == field and tag_id in exif_data:
                            result["camera_info"][field] = str(exif_data[tag_id])

                # Timestamps
                datetime_fields = ["DateTime", "DateTimeOriginal", "DateTimeDigitized"]
                for field in datetime_fields:
                    for tag_id, tag_name in TAGS.items():
                        if tag_name == field and tag_id in exif_data:
                            result["timestamps"][field] = str(exif_data[tag_id])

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
                        result["xmp"] = str(img.info[key])[:5000]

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
