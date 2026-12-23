import base64
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import app


class FakeModel:
    loaded = True

    def analyze(self, raw):
        return ([{"label": "bird", "score": 0.8}, {"label": "cat", "score": 0.15},
                 {"label": "dog", "score": 0.05}], [1.0, 0.0], raw)


class VaultTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.data_patch = patch.multiple(app, DATA=Path(cls.temp.name),
                                       DB=Path(cls.temp.name) / "test.sqlite3", model=FakeModel())
        cls.data_patch.start()
        app.initialize()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        cls.data_patch.stop()
        cls.temp.cleanup()

    def request(self, path, method="GET", data=None):
        body = json.dumps(data).encode() if data is not None else None
        request = urllib.request.Request(self.base + path, data=body, method=method,
                                         headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request) as response:
                content = response.read()
                return response.status, content
        except urllib.error.HTTPError as exc:
            with exc:
                return exc.code, exc.read()

    def test_seed_is_idempotent_and_assets_exist(self):
        app.initialize()
        status, raw = self.request("/api/images")
        self.assertEqual(status, 200)
        images = json.loads(raw)
        self.assertEqual(len(images), 6)
        for item in images:
            status, svg = self.request(item["url"])
            self.assertEqual(status, 200)
            self.assertTrue(ET.fromstring(svg).tag.endswith("svg"))
        self.assertEqual(self.request("/")[0], 200)
        self.assertEqual(self.request("/static/lens.svg")[0], 200)

    def test_image_lifecycle_and_similarity(self):
        payload = {"name": "Test bird", "image": base64.b64encode(b"example image").decode()}
        status, raw = self.request("/api/analyze", "POST", payload)
        self.assertEqual(status, 200)
        token = json.loads(raw)["token"]
        status, raw = self.request("/api/images", "POST", {"token": token})
        self.assertEqual(status, 201)
        item = json.loads(raw)
        self.assertEqual(item["category"], "bird")
        self.assertEqual(self.request(item["url"])[1], b"example image")
        self.assertEqual(self.request("/api/images", "POST", {"token": token})[0], 400)
        status, raw = self.request("/api/images/" + item["id"], "PATCH",
                                   {"name": "Garden bird", "tags": ["Garden", "Bird", "garden"]})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)["tags"], ["garden", "bird"])
        status, raw = self.request("/api/images/" + item["id"] + "/similar")
        self.assertEqual(status, 200)
        self.assertIn("sample-bird", [r["id"] for r in json.loads(raw)])
        self.assertEqual(self.request("/api/images/" + item["id"], "DELETE")[0], 200)
        self.assertEqual(self.request(item["url"])[0], 404)

    def test_invalid_inputs(self):
        self.assertEqual(self.request("/api/analyze", "POST", {"image": "%%%"} )[0], 400)
        self.assertEqual(self.request("/api/analyze", "POST", {"image": ""})[0], 400)
        self.assertEqual(self.request("/api/images", "POST", {"token": "missing"})[0], 400)
        self.assertEqual(self.request("/api/images/missing", "PATCH", {"name": "x", "tags": []})[0], 404)

    def test_cosine(self):
        self.assertAlmostEqual(app.cosine([1, 0], [1, 0]), 1)
        self.assertEqual(app.cosine([1, 0], [0, 1]), 0)
        self.assertEqual(app.cosine([0], [0]), 0)
        self.assertEqual(app.cosine([1], [1, 2]), 0)


if __name__ == "__main__":
    unittest.main()
