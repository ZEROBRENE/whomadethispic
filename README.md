# WhoMadeThisPic

## Image Forensics, Locally.

Privacy-first image forensics and AI-generated image investigation tool. Designed for low-spec hardware (Intel Core i3-4005U, 4GB RAM, no GPU).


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

- **Retro desktop interface**: day and night sky, project files as desktop icons, and a dock
- **Evidence-based verdict**: AI-generated, Edited with AI, Likely a camera photo, or Inconclusive
- **Metadata**: EXIF, XMP, camera details, timestamps, software tags
- **Content Credentials (C2PA)**: reads and validates the signature when present
- **PDF report**: full or summary, generated locally with fpdf2
- Drag and drop, file browser or Ctrl+V

## How the verdict works

No trained model is bundled, so the app does not guess from pixels and shows no percentage.

| Verdict | Based on |
|---------|----------|
| AI-generated | Stable Diffusion, ComfyUI or InvokeAI settings, an AI creator tool name, or the IPTC `trainedAlgorithmicMedia` tag |
| Edited with AI | The IPTC `compositeWithTrainedAlgorithmicMedia` tag |
| Likely a camera photo | Camera make, model and exposure data |
| Inconclusive | None of the above |

**Limits:** metadata can be removed or faked. Most images saved from social media or screenshots will be Inconclusive, including AI ones.

---

## Technology Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.13, FastAPI |
| Metadata | Pillow (EXIF/XMP extraction) |
| C2PA | c2pa-python |
| Forensics | Pillow-based file checks |
| PDF | fpdf2 |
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

5. **Open the app**: `launch.bat` opens http://127.0.0.1:8000/app/ for you.

If you launch manually, run `python -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8000` from the project folder, then open that address.

---

## How to Use

1. Drop, browse for or paste a PNG, JPG or WEBP image (up to 50 MB).
2. Read the verdict and its reasons.
3. Check the Signals, Metadata and Credentials tabs.
4. Click **Save PDF report**. It goes to your Downloads folder.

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
│   ├── verdict.py     # Evidence-based verdict
│   ├── report.py      # PDF report
│   └── tests/         # Pytest suite
├── frontend/          # HTML/CSS/JS frontend
│   ├── index.html
│   ├── styles/main.css
│   └── scripts/main.js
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

23 tests covering metadata, forensics, C2PA, verdicts, PDF export and the API.

---

## Known Limitations

- **No pixel-based AI detection**: an image with no origin record stays Inconclusive.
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
