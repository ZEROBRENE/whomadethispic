"""C2PA / Content Credentials verification module."""

import json
import logging

logger = logging.getLogger(__name__)


def verify_c2pa(image_path: str) -> dict:
    """Read and validate Content Credentials, if the image has any."""
    result = {
        "active": False,
        "status": "missing",
        "manifest": None,
        "validation_errors": [],
        "provenance_summary": "No Content Credentials found in this image.",
    }

    try:
        import c2pa
    except ImportError:
        result["status"] = "unsupported"
        result["provenance_summary"] = "C2PA verification library is not installed."
        return result

    try:
        reader = c2pa.Reader.try_create(image_path)
        if reader is None:
            return result
        with reader:
            store = json.loads(reader.json())
            state = str(reader.get_validation_state() or "Unknown")

        manifest = store.get("manifests", {}).get(store.get("active_manifest"), {})
        signer = (manifest.get("signature_info") or {}).get("issuer", "an unknown signer")
        result.update(active=True, manifest=store)
        result["validation_errors"] = [s.get("code", "") for s in store.get("validation_status", [])]
        if state.lower() in ("valid", "trusted"):
            result["status"] = "valid"
            result["provenance_summary"] = f"Content Credentials with an intact signature from {signer}."
        else:
            result["status"] = "invalid"
            result["provenance_summary"] = f"Content Credentials present but failed validation ({state})."
    except Exception as e:
        logger.warning(f"C2PA verification error: {e}")
        result["status"] = "error"
        result["validation_errors"].append(str(e))
        result["provenance_summary"] = "Content Credentials could not be read."

    return result


__all__ = ["verify_c2pa"]
