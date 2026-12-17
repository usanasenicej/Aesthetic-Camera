from __future__ import annotations

import asyncio
from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest
from uuid import uuid4

from PIL import Image
from sqlalchemy import create_engine

from app import main as app_main


async def _call_asgi(
    method: str,
    path: str,
    *,
    headers: list[tuple[bytes, bytes]] | None = None,
    body: bytes = b"",
) -> tuple[int, dict[str, str], bytes]:
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("ascii"),
        "query_string": b"",
        "headers": headers or [],
        "client": ("127.0.0.1", 12345),
        "server": ("testserver", 80),
    }

    sent_chunks: list[bytes] = []
    status_code = 500
    response_headers: dict[str, str] = {}
    body_sent = False

    async def receive() -> dict[str, object]:
        nonlocal body_sent
        if not body_sent:
            body_sent = True
            return {"type": "http.request", "body": body, "more_body": False}
        return {"type": "http.disconnect"}

    async def send(message: dict[str, object]) -> None:
        nonlocal status_code, response_headers
        if message["type"] == "http.response.start":
            status_code = int(message["status"])  # type: ignore[arg-type]
            raw_headers = message.get("headers", [])
            response_headers = {
                k.decode("latin1").lower(): v.decode("latin1")
                for k, v in raw_headers  # type: ignore[union-attr]
            }
        elif message["type"] == "http.response.body":
            sent_chunks.append(message.get("body", b""))  # type: ignore[arg-type]

    await app_main.app(scope, receive, send)
    return status_code, response_headers, b"".join(sent_chunks)


def _encode_multipart(
    fields: dict[str, str],
    file_field: tuple[str, str, str, bytes],
) -> tuple[list[tuple[bytes, bytes]], bytes]:
    boundary = f"----TestBoundary{uuid4().hex}"
    parts: list[bytes] = []

    for name, value in fields.items():
        parts.append(
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
                f"{value}\r\n"
            ).encode("utf-8")
        )

    field_name, filename, content_type, content = file_field
    parts.append(
        (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'
            f"Content-Type: {content_type}\r\n\r\n"
        ).encode("utf-8")
        + content
        + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    payload = b"".join(parts)
    headers = [
        (b"content-type", f"multipart/form-data; boundary={boundary}".encode("ascii")),
        (b"content-length", str(len(payload)).encode("ascii")),
    ]
    return headers, payload


def _sample_png_bytes() -> bytes:
    buf = BytesIO()
    Image.new("RGB", (32, 24), (70, 90, 120)).save(buf, format="PNG")
    return buf.getvalue()


class ApiIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self._orig_upload_dir = app_main.UPLOAD_DIR
        self._orig_engine = app_main.engine

        temp_root = Path(self._tmpdir.name)
        upload_dir = temp_root / "uploads"
        upload_dir.mkdir()
        db_path = temp_root / "test_photos.db"
        test_engine = create_engine(
            f"sqlite:///{db_path}",
            connect_args={"check_same_thread": False},
        )
        app_main.Base.metadata.create_all(test_engine)
        app_main.UPLOAD_DIR = upload_dir
        app_main.engine = test_engine

    def tearDown(self) -> None:
        app_main.engine.dispose()
        app_main.UPLOAD_DIR = self._orig_upload_dir
        app_main.engine = self._orig_engine
        self._tmpdir.cleanup()

    def test_health_and_presets(self) -> None:
        status, _, body = asyncio.run(_call_asgi("GET", "/health"))
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"status": "ok", "processing": "optional"})

        status, _, body = asyncio.run(_call_asgi("GET", "/lighting/presets"))
        self.assertEqual(status, 200)
        presets = json.loads(body)
        self.assertIn("warm_portrait", presets)
        self.assertIn("blue_studio", presets)
        self.assertIn("product_spotlight", presets)
        self.assertIn("golden_hour", presets)
        self.assertIn("dramatic_rim", presets)

        status, _, detail_body = asyncio.run(_call_asgi("GET", "/lighting/presets/golden_hour"))
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(detail_body)["name"], "Golden Hour")

        missing_preset_status, _, _ = asyncio.run(
            _call_asgi("GET", "/lighting/presets/unknown_preset")
        )
        self.assertEqual(missing_preset_status, 404)

        stats_status, _, stats_body = asyncio.run(_call_asgi("GET", "/stats"))
        self.assertEqual(stats_status, 200)
        stats = json.loads(stats_body)
        self.assertEqual(stats["photo_count"], 0)
        self.assertEqual(stats["presets_count"], 5)

    def test_lighting_process_returns_jpeg_and_rejects_invalid_files(self) -> None:
        headers, body = _encode_multipart(
            {
                "center_x": "0.5",
                "center_y": "0.4",
                "radius": "0.5",
                "intensity": "0.7",
                "softness": "0.6",
                "color_r": "255",
                "color_g": "210",
                "color_b": "160",
                "ambient_dim": "0.25",
                "warmth": "0.15",
                "contrast": "0.2",
                "vignette": "0.3",
            },
            ("file", "sample.png", "image/png", _sample_png_bytes()),
        )
        status, resp_headers, resp_body = asyncio.run(
            _call_asgi("POST", "/lighting/process", headers=headers, body=body)
        )
        self.assertEqual(status, 200)
        self.assertEqual(resp_headers.get("content-type"), "image/jpeg")
        with Image.open(BytesIO(resp_body)) as out:
            self.assertEqual(out.size, (32, 24))

        bad_headers, bad_body = _encode_multipart(
            {},
            ("file", "notes.txt", "text/plain", b"not an image"),
        )
        bad_status, _, _ = asyncio.run(
            _call_asgi("POST", "/lighting/process", headers=bad_headers, body=bad_body)
        )
        self.assertEqual(bad_status, 400)

    def test_photo_upload_list_download_and_delete(self) -> None:
        headers, body = _encode_multipart(
            {},
            ("file", "studio.png", "image/png", _sample_png_bytes()),
        )
        status, _, resp_body = asyncio.run(
            _call_asgi("POST", "/photos", headers=headers, body=body)
        )
        self.assertEqual(status, 200)
        created = json.loads(resp_body)
        photo_id = created["id"]
        self.assertTrue(created["filename"].endswith(".png"))

        status, _, list_body = asyncio.run(_call_asgi("GET", "/photos"))
        self.assertEqual(status, 200)
        items = json.loads(list_body)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["id"], photo_id)

        detail_status, _, detail_body = asyncio.run(_call_asgi("GET", f"/photos/{photo_id}"))
        self.assertEqual(detail_status, 200)
        self.assertEqual(json.loads(detail_body)["id"], photo_id)

        missing_detail_status, _, _ = asyncio.run(_call_asgi("GET", "/photos/999999"))
        self.assertEqual(missing_detail_status, 404)

        status, file_headers, file_body = asyncio.run(
            _call_asgi("GET", f"/photos/{photo_id}/file")
        )
        self.assertEqual(status, 200)
        self.assertEqual(file_headers.get("content-type"), "image/png")
        self.assertGreater(len(file_body), 0)

        status, _, del_body = asyncio.run(_call_asgi("DELETE", f"/photos/{photo_id}"))
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(del_body)["deleted"])

        missing_status, _, _ = asyncio.run(_call_asgi("GET", f"/photos/{photo_id}/file"))
        self.assertEqual(missing_status, 404)


if __name__ == "__main__":
    unittest.main()
