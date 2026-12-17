from __future__ import annotations

import numpy as np


def clamp_channel(value: float) -> float:
    return max(0.0, min(255.0, value))


def mix_rgb(
    base: tuple[float, float, float],
    light: tuple[float, float, float],
    amount: float,
) -> tuple[float, float, float]:
    amount = max(0.0, min(1.0, amount))
    return (
        base[0] + (light[0] - base[0]) * amount,
        base[1] + (light[1] - base[1]) * amount,
        base[2] + (light[2] - base[2]) * amount,
    )


def apply_warmth(pixels: np.ndarray, warmth: float) -> np.ndarray:
    """Adjust color temperature in -1.0 (cool) to 1.0 (warm) space."""
    clamped = max(-1.0, min(1.0, float(warmth)))
    if abs(clamped) < 1e-6:
        return pixels

    shift = clamped * 28.0
    adjusted = pixels.copy()
    adjusted[..., 0] = np.clip(adjusted[..., 0] + shift, 0.0, 255.0)
    adjusted[..., 1] = np.clip(adjusted[..., 1] + shift * 0.2, 0.0, 255.0)
    adjusted[..., 2] = np.clip(adjusted[..., 2] - shift, 0.0, 255.0)
    return adjusted


def apply_contrast(pixels: np.ndarray, contrast: float) -> np.ndarray:
    """Scale pixel contrast around mid-gray in -0.5 to 0.5 space."""
    clamped = max(-0.5, min(0.5, float(contrast)))
    if abs(clamped) < 1e-6:
        return pixels

    factor = 1.0 + clamped
    return np.clip((pixels - 127.5) * factor + 127.5, 0.0, 255.0)
