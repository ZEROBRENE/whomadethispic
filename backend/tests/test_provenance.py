"""Tests for C2PA provenance verification."""

import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from provenance.verify import verify_c2pa


def test_verify_c2pa_no_credentials():
    """Test C2PA verification on an image without credentials."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a simple PNG without C2PA metadata
        from PIL import Image
        path = os.path.join(tmpdir, "test.png")
        Image.new("RGB", (100, 100)).save(path)

        result = verify_c2pa(path)

        assert "active" in result
        assert "status" in result
        assert "provenance_summary" in result
        assert result["active"] is False


def test_verify_c2pa_invalid_file():
    """Test C2PA verification on an invalid file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, "bad.png")
        with open(path, "wb") as f:
            f.write(b"not an image")

        result = verify_c2pa(path)

        # Should not crash
        assert "status" in result
        assert "provenance_summary" in result
