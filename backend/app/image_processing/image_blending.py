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


def apply_vignette(base: np.ndarray, vignette: float) -> np.ndarray:
    """Darken frame edges radially toward corners in 0.0 to 0.85 space."""
    strength = max(0.0, min(0.85, float(vignette)))
    if strength < 1e-6:
        return base

    height, width = base.shape[:2]
    ys, xs = np.ogrid[:height, :width]
    nx = (xs - (width - 1) / 2.0) / max(1.0, width / 2.0)
    ny = (ys - (height - 1) / 2.0) / max(1.0, height / 2.0)
    radial = np.clip(np.sqrt(nx * nx + ny * ny) / np.sqrt(2.0), 0.0, 1.0)
    mask = 1.0 - strength * (radial**1.8)
    return base * mask[..., None]
