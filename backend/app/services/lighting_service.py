from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO

from PIL import Image, ImageOps

from app.image_processing.spotlight import apply_spotlight

PRESETS = {
    "warm_portrait": {
        "name": "Warm Portrait",
        "center_x": 0.5,
        "center_y": 0.38,
        "radius": 0.55,
        "intensity": 0.58,
        "softness": 0.72,
        "ambient_dim": 0.18,
        "warmth": 0.12,
        "color": [255, 224, 178],
    },
    "blue_studio": {
        "name": "Blue Studio",
        "center_x": 0.5,
        "center_y": 0.5,
        "radius": 0.7,
        "intensity": 0.46,
        "softness": 0.52,
        "ambient_dim": 0.24,
        "warmth": -0.1,
        "color": [68, 138, 255],
    },
    "product_spotlight": {
        "name": "Product Spotlight",
        "center_x": 0.5,
        "center_y": 0.42,
        "radius": 0.32,
        "intensity": 0.78,
        "softness": 0.34,
        "ambient_dim": 0.35,
        "warmth": 0.0,
        "color": [255, 255, 255],
    },
    "golden_hour": {
        "name": "Golden Hour",
        "center_x": 0.38,
        "center_y": 0.32,
        "radius": 0.68,
        "intensity": 0.64,
        "softness": 0.78,
        "ambient_dim": 0.14,
        "warmth": 0.32,
        "color": [255, 179, 71],
    },
    "dramatic_rim": {
        "name": "Dramatic Rim",
        "center_x": 0.72,
        "center_y": 0.36,
        "radius": 0.42,
        "intensity": 0.82,
        "softness": 0.4,
        "ambient_dim": 0.48,
        "warmth": -0.08,
        "color": [179, 136, 255],
    },
}


def get_preset(preset_id: str) -> dict[str, object] | None:
    """Return a studio lighting preset by its identifier, or None if missing."""
    return PRESETS.get(preset_id)


@dataclass
class LightingRequest:
    center_x: float
    center_y: float
    radius: float
    intensity: float
    softness: float
    color: tuple[int, int, int]
    ambient_dim: float = 0.0
    warmth: float = 0.0
    contrast: float = 0.0
    vignette: float = 0.0

    def __post_init__(self) -> None:
        self.center_x = max(0.0, min(1.0, float(self.center_x)))
        self.center_y = max(0.0, min(1.0, float(self.center_y)))
        self.radius = max(0.05, min(1.5, float(self.radius)))
        self.intensity = max(0.0, min(1.5, float(self.intensity)))
        self.softness = max(0.02, min(0.98, float(self.softness)))
        self.ambient_dim = max(0.0, min(0.85, float(self.ambient_dim)))
        self.warmth = max(-1.0, min(1.0, float(self.warmth)))
        self.contrast = max(-0.5, min(0.5, float(self.contrast)))
        self.vignette = max(0.0, min(0.85, float(self.vignette)))
        self.color = tuple(max(0, min(255, int(channel))) for channel in self.color)


def process_lighting(image_bytes: bytes, request: LightingRequest) -> bytes:
    with Image.open(BytesIO(image_bytes)) as raw_image:
        image = ImageOps.exif_transpose(raw_image)
        result = apply_spotlight(
            image,
            center_x=request.center_x,
            center_y=request.center_y,
            radius=request.radius,
            intensity=request.intensity,
            softness=request.softness,
            color=request.color,
            ambient_dim=request.ambient_dim,
            warmth=request.warmth,
            contrast=request.contrast,
            vignette=request.vignette,
        )
        output = BytesIO()
        result.save(output, format="JPEG", quality=92, optimize=True)
        return output.getvalue()
