"""Tests for the forensic analysis module."""

import os
import sys
import tempfile
from PIL import Image

# Ensure the backend modules are importable
sys.path.insert(0, os.path.dirname(__file__))

from forensic.analysis import run_forensic_checks, check_file_structure

# Path to test assets
TEST_ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")


def _make_temp_jpeg(width, height, tmpdir):
    """Create a small JPEG test file."""
    path = os.path.join(tmpdir, "test.jpg")
    img = Image.new("RGB", (width, height), color=(255, 0, 0))
    img.save(path, "JPEG", quality=90)
    return path


def _make_temp_png(width, height, tmpdir):
    """Create a small PNG test file."""
    path = os.path.join(tmpdir, "test.png")
    img = Image.new("RGB", (width, height), color=(0, 255, 0))
    img.save(path, "PNG")
    return path


def test_forensic_checks_jpeg():
    """Test forensic checks on a JPEG image."""
    with tempfile.TemporaryDirectory() as tmpdir:
        path = _make_temp_jpeg(1920, 1080, tmpdir)
        findings = run_forensic_checks(path)

        assert isinstance(findings, list)
        assert len(findings) > 0

        # Check that each finding has required fields
        for finding in findings:
            assert "title" in finding
            assert "evidence" in finding
            assert "explanation" in finding
            assert "confidence" in finding
            assert "limitations" in finding


def test_forensic_checks_png():
    """Test forensic checks on a PNG image."""
    with tempfile.TemporaryDirectory() as tmpdir:
        path = _make_temp_png(800, 600, tmpdir)
        findings = run_forensic_checks(path)

        assert isinstance(findings, list)

        for finding in findings:
            assert "title" in finding


def test_file_structure_valid_jpeg():
    """Test file structure validation on a valid JPEG."""
    with tempfile.TemporaryDirectory() as tmpdir:
        path = _make_temp_jpeg(100, 100, tmpdir)
        result = check_file_structure(path)

        assert result["valid"] is True
        assert result["format"] == "JPEG"


def test_file_structure_invalid():
    """Test file structure validation on an invalid file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, "not_an_image.jpg")
        # Write non-image content
        with open(path, "wb") as f:
            f.write(b"not an image file")

        result = check_file_structure(path)

        assert result["valid"] is False
        assert len(result["issues"]) > 0
