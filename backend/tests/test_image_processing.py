from __future__ import annotations

from io import BytesIO
import unittest

import numpy as np
from PIL import Image

from app.image_processing.color_adjustment import apply_contrast, apply_warmth
from app.image_processing.image_blending import apply_ambient_dim, apply_vignette, screen_blend
from app.image_processing.spotlight import apply_spotlight
from app.services.lighting_service import LightingRequest, get_preset, process_lighting


class ImageProcessingTests(unittest.TestCase):
    def test_apply_warmth_shifts_channels(self) -> None:
        base = np.full((4, 4, 3), 120.0, dtype=np.float32)

        unchanged = apply_warmth(base, 0.0)
        self.assertTrue(np.array_equal(unchanged, base))

        warmer = apply_warmth(base, 0.5)
        self.assertGreater(warmer[0, 0, 0], 120.0)
        self.assertLess(warmer[0, 0, 2], 120.0)

        cooler = apply_warmth(base, -0.5)
        self.assertLess(cooler[0, 0, 0], 120.0)
        self.assertGreater(cooler[0, 0, 2], 120.0)

    def test_ambient_dim_darkens_outer_region_more_than_center(self) -> None:
        base = np.full((5, 5, 3), 100.0, dtype=np.float32)
        falloff = np.zeros((5, 5), dtype=np.float32)
        falloff[2, 2] = 1.0

        dimmed = apply_ambient_dim(base, falloff, 0.5)
        self.assertAlmostEqual(float(dimmed[2, 2, 0]), 100.0, places=3)
        self.assertAlmostEqual(float(dimmed[0, 0, 0]), 50.0, places=3)

    def test_screen_blend_and_spotlight_illuminate_center(self) -> None:
        dark = np.zeros((2, 2, 3), dtype=np.float32)
        overlay = np.full((2, 2, 3), 127.5, dtype=np.float32)
        self.assertTrue(np.allclose(screen_blend(dark, overlay), 127.5))

        image = Image.new("RGB", (60, 60), (40, 40, 40))
        lit = apply_spotlight(
            image,
            center_x=0.5,
            center_y=0.5,
            radius=0.35,
            intensity=0.8,
            softness=0.5,
            color=(255, 220, 180),
            ambient_dim=0.3,
            warmth=0.1,
        )
        center_px = lit.getpixel((30, 30))
        corner_px = lit.getpixel((0, 0))
        self.assertGreater(sum(center_px), sum(corner_px))

    def test_lighting_request_clamps_bounds(self) -> None:
        req = LightingRequest(
            center_x=2.0,
            center_y=-1.0,
            radius=0.0,
            intensity=5.0,
            softness=1.0,
            color=(-10, 300, 128),
            ambient_dim=2.0,
            warmth=-3.0,
            contrast=2.0,
            vignette=2.0,
        )
        self.assertEqual(req.center_x, 1.0)
        self.assertEqual(req.center_y, 0.0)
        self.assertEqual(req.radius, 0.05)
        self.assertEqual(req.intensity, 1.5)
        self.assertEqual(req.softness, 0.98)
        self.assertEqual(req.color, (0, 255, 128))
        self.assertEqual(req.ambient_dim, 0.85)
        self.assertEqual(req.warmth, -1.0)
        self.assertEqual(req.contrast, 0.5)
        self.assertEqual(req.vignette, 0.85)

    def test_apply_contrast_and_vignette(self) -> None:
        base = np.array([[[200.0, 200.0, 200.0], [50.0, 50.0, 50.0]]], dtype=np.float32)
        self.assertTrue(np.array_equal(apply_contrast(base, 0.0), base))

        higher = apply_contrast(base, 0.4)
        self.assertGreater(higher[0, 0, 0], 200.0)
        self.assertLess(higher[0, 1, 0], 50.0)

        frame = np.full((21, 21, 3), 180.0, dtype=np.float32)
        vignetted = apply_vignette(frame, 0.6)
        self.assertAlmostEqual(float(vignetted[10, 10, 0]), 180.0, places=2)
        self.assertLess(float(vignetted[0, 0, 0]), 120.0)

    def test_get_preset_returns_expected_entries(self) -> None:
        self.assertIsNotNone(get_preset("golden_hour"))
        self.assertIsNotNone(get_preset("dramatic_rim"))
        self.assertIsNone(get_preset("nonexistent_preset"))

    def test_process_lighting_respects_exif_orientation(self) -> None:
        raw = Image.new("RGB", (40, 20), (100, 110, 120))
        exif = raw.getexif()
        exif[274] = 6  # Orientation: 90 deg CW -> transposed dimensions should be 20x40
        buf = BytesIO()
        raw.save(buf, format="JPEG", exif=exif.tobytes())

        processed = process_lighting(
            buf.getvalue(),
            LightingRequest(
                center_x=0.5,
                center_y=0.5,
                radius=0.45,
                intensity=0.5,
                softness=0.5,
                color=(255, 255, 255),
            ),
        )
        with Image.open(BytesIO(processed)) as result:
            self.assertEqual(result.size, (20, 40))


if __name__ == "__main__":
    unittest.main()
