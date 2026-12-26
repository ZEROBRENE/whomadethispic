"""Tests for the ML detector module."""

import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from backend.ml.detector import MlDetector, detector


def test_detector_default_unavailable():
    """By default, no ML model should be available."""
    d = MlDetector()
    assert d.is_available() is False


def test_detector_detect_unavailable():
    """detect() should return available=False when no model is loaded."""
    with tempfile.TemporaryDirectory() as tmpdir:
        from PIL import Image
        path = os.path.join(tmpdir, "test.png")
        Image.new("RGB", (100, 100)).save(path)

        result = detector.detect(path)

        assert result["available"] is False
        assert result["model_name"] is None
        assert result["score"] is None
