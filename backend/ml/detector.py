"""Optional AI image detection module.

This module provides a clean extension point for optional CPU-compatible
AI image detection models. By default, no model is installed and detection
gracefully falls back to "unavailable".

Do NOT fake AI detection. All results are clearly labeled as unavailable
when no model is configured.
"""

import logging

logger = logging.getLogger(__name__)


class MlDetector:
    """Modular ML detector interface.

    Subclass this and wire into backend/api/routes.py to add a real model.
    """

    def __init__(self):
        self.available = False
        self.model_name = None
        self.model_version = None
        self.model_path = None

    def is_available(self) -> bool:
        """Return True if a detection model is loaded and ready."""
        return self.available

    def detect(self, image_path: str) -> dict:
        """Run AI detection on an image.

        Returns a dict with:
        - available: whether detection was performed
        - model_name: name of the model used
        - model_version: version of the model
        - score: raw output score (if available)
        - interpretation: human-readable interpretation
        - limitations: known limitations of this model
        """
        return {
            "available": False,
            "model_name": None,
            "model_version": None,
            "score": None,
            "interpretation": "No AI detection model is installed. "
                             "AI detection is optional and not required for "
                             "basic forensic analysis.",
            "limitations": "Without a trained model, no AI detection can be performed. "
                          "Do not interpret the absence of a model result as evidence "
                          "that an image is or is not AI-generated."
        }


# Singleton instance
detector = MlDetector()

__all__ = ["MlDetector", "detector"]
