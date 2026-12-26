# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 0.1.0   | ✅        |

## Reporting a Vulnerability

Please report security issues directly to the repository maintainer via GitHub Issues. Do not disclose vulnerabilities publicly until they have been addressed.

## Privacy Guarantees

- **No cloud AI APIs** — all processing is local.
- **No image uploads** — images never leave your machine.
- **No telemetry** — no usage data is collected.
- **No remote resource loading** — the frontend loads no external scripts or fonts.
- **Localhost-only** — the backend binds to `127.0.0.1` only by default.

## File Handling

- All uploaded images are validated as real images before processing.
- Maximum file size: 50 MB.
- Maximum image dimension: 10,000 × 10,000 pixels.
- Decompression bomb protection via Pillow's `verify()`.
- Temporary files are deleted after analysis completes.
