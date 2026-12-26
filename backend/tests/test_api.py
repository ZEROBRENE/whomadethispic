"""Integration tests for the FastAPI backend."""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(__file__))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "name" in response.json()
    assert response.json()["name"] == "WhoMadeThisPic"


def test_analyze_invalid_file():
    """Uploading a non-image file should return 400."""
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
        f.write(b"not an image")
        path = f.name

    try:
        with open(path, "rb") as f:
            response = client.post(
                "/analyze",
                files={"file": ("bad.txt", f, "text/plain")}
            )
        assert response.status_code == 400
    finally:
        os.unlink(path)


def test_analyze_valid_image():
    """Uploading a valid image should return 200 with analysis results."""
    with tempfile.TemporaryDirectory() as tmpdir:
        from PIL import Image
        path = os.path.join(tmpdir, "test.png")
        Image.new("RGB", (100, 100), color=(255, 0, 0)).save(path)

        with open(path, "rb") as f:
            response = client.post(
                "/analyze",
                files={"file": ("test.png", f, "image/png")}
            )

        assert response.status_code == 200
        data = response.json()
        assert "image_info" in data
        assert "metadata" in data
        assert "forensics" in data
        assert "provenance" in data
        assert "ml_detection" in data
