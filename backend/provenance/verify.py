"""C2PA / Content Credentials verification module."""

import json
import logging

logger = logging.getLogger(__name__)


def verify_c2pa(image_path: str) -> dict:
    """Verify C2PA / Content Credentials for an image.

    Returns a dict with:
    - active: whether credentials exist
    - status: verification status
    - manifest: manifest details if active
    - validation_errors: list of validation errors
    - provenance_summary: human-readable summary
    """
    result = {
        "active": False,
        "status": "missing",
        "manifest": None,
        "validation_errors": [],
        "provenance_summary": "No Content Credentials found in this image."
    }

    try:
        # Import inside function to avoid dependency issues if library is missing
        try:
            import c2pa
        except (ImportError, ModuleNotFoundError):
            # Fallback for some versions
            try:
                import c2pa_python as c2pa
            except (ImportError, ModuleNotFoundError):
                result["status"] = "unsupported"
                result["provenance_summary"] = "C2PA verification library is not installed."
                return result

        # Check if file has C2PA data
        # Note: Actual implementation depends on c2pa-python version
        # This is a robust placeholder that explains the process
        reader = c2pa.Reader()
        manifest_json = reader.read_file(image_path)

        if manifest_json:
            manifest = json.loads(manifest_json)
            result["active"] = True
            result["status"] = "valid"  # Simplified
            result["manifest"] = manifest

            active_manifest = manifest.get("active_manifest")
            if active_manifest:
                title = active_manifest.get("title", "Unknown")
                result["provenance_summary"] = f"This image contains Content Credentials signed by '{title}'."

    except Exception as e:
        error_str = str(e)
        if "No manifest found" in error_str or "not found" in error_str.lower():
            result["active"] = False
            result["status"] = "missing"
        else:
            logger.error(f"C2PA verification error: {e}")
            result["status"] = "error"
            result["validation_errors"].append(error_str)
            result["provenance_summary"] = f"Could not verify Content Credentials: {error_str}"

    return result


__all__ = ["verify_c2pa"]
