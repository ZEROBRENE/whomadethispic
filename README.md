# WhoMadeThisPic

## Image Forensics, Locally.

Privacy-first image forensics and AI-generated image investigation tool. Designed for low-spec hardware (Intel Core i3-4005U, 4GB RAM, no GPU).

![WhoMadeThisPic](docs/screenshot.png)

---

## Overview

WhoMadeThisPic helps you investigate whether an image might have been AI-generated, edited, or has unusual metadata — all **locally on your computer**. Your images never leave your device.

### Core Principles

| Principle | How We Deliver |
|-----------|----------------|
| Privacy first | All processing local; no cloud |
| No cloud AI APIs | No external model inference |
| No mandatory accounts | Open and run immediately |
| No image uploads | Files never leave your computer |
| No telemetry | Nothing is sent anywhere |
| Lightweight | Runs on 4GB RAM, no GPU |
| Transparent | Every finding has evidence, explanation, and limitations |

---

## Features

### Implemented

| Feature | Description |
|---------|-------------|
| **Image Upload** | Drag-and-drop or file browser; PNG, JPG, JPEG, WEBP |
| **Metadata Investigation** | EXIF, XMP, camera info, timestamps, software signatures |
| **C2PA Verification** | Content Credentials inspection via c2pa-python |
| **Image Forensics** | Compression analysis, dimension validation, consistency checks |
| **Optional ML Detection** | Clean extension point for optional CPU-compatible models |
| **Final Report** | Structured analysis with evidence summary and limitations |

### Planned (not yet implemented)

- PDF report export
- ML model integration (optional, CPU-only)

---

## Technology Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.13, FastAPI |
| Metadata | Pillow (EXIF/XMP extraction) |
| C2PA | c2pa-python |
| Forensics | Pillow-based statistical checks |
| Frontend | Vanilla HTML5 / CSS3 / JavaScript |
| Testing | pytest |
| CI | GitHub Actions |

---

## Installation

### Windows 10

1. **Clone the repository**
   ```bash
   git clone https://github.com/ZEROBRENE/whomadethispic.git
   cd whomadethispic
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch**
   ```bash
   .\launch.bat
   ```

   Or manually:
   ```bash
   cd backend
   python -m uvicorn main:app --host 127.0.0.1 --port 8000
   ```

5. **Open the app**: Open `frontend/index.html` in your browser. The frontend talks to `http://127.0.0.1:8000`.

---

## How to Use

1. **Drag and drop** an image (PNG, JPG, JPEG, WEBP) onto the upload zone, or click to browse.
2. **Wait for analysis** — the app runs metadata extraction, forensic checks, C2PA verification, and optional ML detection.
3. **Review results** — view evidence summary, metadata findings, provenance status, and forensic indicators.
4. **Export** — save the JSON report for your records.

---

## Privacy & Security

- Your images are processed entirely on your local machine.
- No images or metadata are uploaded to any external service.
- No telemetry or analytics.
- Backend binds to `127.0.0.1` only (localhost-only by default).
- Files are validated before processing (size, format, dimension limits).
- Temporary files are deleted after analysis.

---

## C2PA / Content Credentials

C2PA is a standard for digital provenance. If an image contains Content Credentials:

- **Valid**: The image was signed by a trusted source; the signature is intact.
- **Invalid**: The signature does not verify (tampered or corrupted).
- **Missing**: No credentials were embedded.
- **Unverifiable**: The format is present but cannot be verified.

Valid credentials establish information about a signed provenance record — they do **not** guarantee the entire history of an image.

---

## AI Detection — Important Limitations

WhoMadeThisPic does **not** claim to conclusively identify AI-generated images.

- Metadata absence is **not** evidence of AI generation.
- Statistical anomalies are **not** definitive proof.
- No trained ML model is bundled by default.
- Optional ML models must be installed manually and are clearly labeled.

Do not treat any finding as proof that an image is AI-generated. The tool communicates evidence, not certainty.

---

## Hardware Requirements

| Component | Minimum |
|-----------|---------|
| CPU | Intel Core i3-4005U or equivalent |
| RAM | 4 GB |
| GPU | None required (integrated graphics OK) |
| Storage | 500 MB free |
| OS | Windows 10 / 11 |

---

## Project Structure

```
whomadethispic/
├── backend/           # FastAPI backend
│   ├── api/           # Route handlers
│   ├── forensic/      # Image forensics engine
│   ├── metadata/      # EXIF/XMP extraction
│   ├── ml/            # Optional ML detector
│   ├── provenance/    # C2PA verification
│   ├── main.py        # Application entry point
│   └── tests/         # Pytest suite
├── frontend/          # HTML/CSS/JS frontend
│   ├── index.html
│   ├── styles/main.css
│   └── scripts/main.js
├── docs/              # Documentation
├── .github/workflows/ # CI/CD
├── .gitignore
├── LICENSE
├── README.md
├── CONTRIBUTING.md
├── SECURITY.md
├── requirements.txt
└── launch.bat
```

---

## Running Tests

```bash
cd backend
python -m pytest tests/ -v
```

16 tests covering metadata, forensics, C2PA, ML detector, and API integration.

---

## Known Limitations

- **No bundled ML model**: AI detection requires manual installation of a compatible model.
- **No PDF export**: JSON export only (planned).
- **Single-image processing**: Batch analysis not yet supported.
- **Windows-focused**: Tested on Windows 10.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

---

## License

MIT License. See [LICENSE](LICENSE).

---

*Built with privacy and transparency as core values. WhoMadeThisPic — Image Forensics, Locally.*
