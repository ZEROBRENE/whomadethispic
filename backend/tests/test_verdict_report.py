import io
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient
from PIL import Image
from PIL.PngImagePlugin import PngInfo

from main import app

client = TestClient(app)


def _analyze(fmt="PNG", name="a.png", **save):
    buf = io.BytesIO()
    Image.new("RGB", (64, 64)).save(buf, fmt, **save)
    return client.post("/analyze", files={"file": (name, buf.getvalue(), "image/png")}).json()


def test_plain_image_is_inconclusive():
    result = _analyze()
    assert result["verdict"]["code"] == "inconclusive"
    assert result["provenance"]["status"] == "missing"


def test_generation_settings_detected():
    info = PngInfo()
    info.add_text("parameters", "a cat\nSteps: 20, Sampler: Euler a, CFG scale: 7")
    assert _analyze(pnginfo=info)["verdict"]["code"] == "ai_generated"


def test_camera_record_detected():
    exif = Image.Exif()
    exif[0x010F], exif[0x0110] = "Canon", "EOS 80D"
    exif.get_ifd(0x8769)[0x829A] = 0.01
    result = _analyze("JPEG", "a.jpg", exif=exif)
    assert result["verdict"]["code"] == "camera"


def test_pdf_export_with_unicode_and_long_words():
    result = _analyze(name="फोटो—" + "x" * 150 + ".png")
    for detail in ("summary", "full"):
        response = client.post("/export/pdf", json={"result": result, "detail": detail})
        assert response.status_code == 200, response.text
        assert response.content.startswith(b"%PDF")


def test_frontend_served():
    assert client.get("/app/").status_code == 200
