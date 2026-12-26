"""Tests for the metadata extraction module."""

import os
import sys
import tempfile
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from metadata.extract import extract_metadata, check_metadata_consistency


def _make_temp_png(width, height, tmpdir, exif=False):
    path = os.path.join(tmpdir, "test.png")
    img = Image.new("RGB", (width, height), color=(0, 255, 0))
    img.save(path, "PNG")
    return path


def _make_temp_jpeg(width, height, tmpdir):
    path = os.path.join(tmpdir, "test.jpg")
    img = Image.new("RGB", (width, height), color=(255, 0, 0))
    img.save(path, "JPEG", quality=90)
    return path


def test_extract_metadata_png():
    with tempfile.TemporaryDirectory() as tmpdir:
        path = _make_temp_png(800, 600, tmpdir)
        result = extract_metadata(path)

        assert "format_info" in result
        assert result["format_info"]["format"] == "PNG"
        assert "dimensions" in result
        assert result["dimensions"]["width"] == 800
        assert result["dimensions"]["height"] == 600


def test_extract_metadata_jpeg():
    with tempfile.TemporaryDirectory() as tmpdir:
        path = _make_temp_jpeg(1920, 1080, tmpdir)
        result = extract_metadata(path)

        assert result["format_info"]["format"] == "JPEG"
        assert result["dimensions"]["width"] == 1920
        assert result["dimensions"]["height"] == 1080


def test_metadata_consistency_missing_metadata():
    """Missing metadata should produce low-confidence findings, not AI claims."""
    metadata = {"exif": {}, "software": None, "format_info": {}, "timestamps": {}}
    findings = check_metadata_consistency(metadata)

    # Should contain finding about missing metadata
    titles = [f["title"] for f in findings]
    assert any("No EXIF" in t for t in titles)

    # Confidence should be low for missing metadata findings
    for f in findings:
        assert f["confidence"] != "high"
        # No finding should say "AI-generated"
        assert "AI-generated" not in f["title"].lower()


def test_metadata_consistency_with_metadata():
    metadata = {
        "exif": {"Software": "Adobe Photoshop CC"},
        "software": "Adobe Photoshop CC",
        "format_info": {},
        "timestamps": {"DateTime": "2024:01:01 12:00:00"},
    }
    findings = check_metadata_consistency(metadata)

    # Should not flag AI for having software info
    ai_findings = [f for f in findings if "AI" in f["title"]]
    assert len(ai_findings) == 0
