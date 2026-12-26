"""Evidence-based verdict.

No trained model is bundled, so this never invents a probability. It reports
what the file itself says about its origin, and says "inconclusive" otherwise.
"""

import re

from PIL import Image

# IPTC digital source types (used by C2PA manifests and XMP)
MARKER_EDITED = b"compositeWithTrainedAlgorithmicMedia"
MARKER_GENERATED = b"trainedAlgorithmicMedia"

GENERATORS = [
    "midjourney", "stable diffusion", "stable-diffusion", "sdxl", "comfyui",
    "automatic1111", "invokeai", "novelai", "dall-e", "dall·e", "openai",
    "adobe firefly", "google imagen", "flux.1", "leonardo.ai", "ideogram",
]


def _scan_markers(path: str) -> set:
    """Search the file in chunks for IPTC AI source types (low memory)."""
    found, tail = set(), b""
    with open(path, "rb") as handle:
        while chunk := handle.read(1 << 20):
            data = tail + chunk
            if MARKER_EDITED in data:
                found.add("edited")
            # Capital T in the "composite" variant, so this does not match it
            if MARKER_GENERATED in data:
                found.add("generated")
            tail = data[-64:]
    return found


def _generator_traces(path: str, metadata: dict) -> list:
    traces = []
    with Image.open(path) as img:
        text = {k: v for k, v in img.info.items() if isinstance(v, str)}

    if re.search(r"Steps: \d+.*Sampler", text.get("parameters", ""), re.S):
        traces.append("Stable Diffusion generation settings stored in the file")
    if "class_type" in text.get("prompt", "") + text.get("workflow", ""):
        traces.append("ComfyUI workflow stored in the file")
    if "invokeai_metadata" in text:
        traces.append("InvokeAI generation settings stored in the file")

    # Only fields that name the creating tool; captions could merely mention AI
    exif = metadata.get("exif", {})
    xmp = metadata.get("xmp") or ""
    tools = [metadata.get("software"), exif.get("Make"), exif.get("Model"), text.get("Software")]
    tools += re.findall(r'CreatorTool(?:="|>)([^"<]+)', xmp)
    for tool in filter(None, tools):
        if any(name in str(tool).lower() for name in GENERATORS):
            traces.append(f"Creator tool is named as: {str(tool)[:80]}")
            break
    return traces


def build_verdict(path: str, metadata: dict, provenance: dict) -> dict:
    markers = _scan_markers(path)
    traces = _generator_traces(path, metadata)
    camera = metadata.get("camera_info", {})
    signed = provenance.get("status") == "valid"

    def verdict(code, label, strength, summary, reasons):
        return {"code": code, "label": label, "strength": strength,
                "summary": summary, "reasons": reasons}

    if "generated" in markers:
        traces.insert(0, "File declares the IPTC source type 'trainedAlgorithmicMedia'")
    if traces:
        return verdict(
            "ai_generated", "AI-generated", "Strong" if signed or "generated" in markers else "Good",
            "The file itself records that an AI tool made it.", traces)

    if "edited" in markers:
        return verdict(
            "ai_edited", "Edited with AI", "Strong" if signed else "Good",
            "The file declares that part of it was made with generative AI.",
            ["File declares 'compositeWithTrainedAlgorithmicMedia'"])

    exposure = [k for k in ("ExposureTime", "FNumber", "ISOSpeedRatings") if k in camera]
    if camera.get("Make") and camera.get("Model") and exposure:
        return verdict(
            "camera", "Likely a camera photo", "Moderate",
            "Camera details are present. Metadata can be copied or faked, so this is not proof.",
            [f"Camera: {camera['Make']} {camera['Model']}",
             "Exposure data recorded: " + ", ".join(exposure)])

    return verdict(
        "inconclusive", "Inconclusive", "None",
        "The file carries no reliable clue either way. This is common for screenshots "
        "and images saved from social media, and does not mean the image is real or AI.",
        ["No AI generation record found", "No complete camera record found"])
