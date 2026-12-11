from __future__ import annotations

import numpy as np


def screen_blend(base: np.ndarray, overlay: np.ndarray) -> np.ndarray:
    """Screen-blend two float RGB arrays in 0..255 space."""
    return 255.0 - ((255.0 - base) * (255.0 - overlay) / 255.0)


def apply_ambient_dim(
    base: np.ndarray,
    falloff: np.ndarray,
    ambient_dim: float,
) -> np.ndarray:
    """Darken regions outside the spotlight falloff for studio backdrop contrast."""
    strength = max(0.0, min(0.85, float(ambient_dim)))
    if strength < 1e-6:
        return base
    gain = 1.0 - strength * (1.0 - falloff[..., None])
    return base * gain
