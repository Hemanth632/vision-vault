"""Vision Vault local web application. Run with python app.py."""
from __future__ import annotations

import base64
import binascii
from contextlib import contextmanager
import io
import json
import math
import mimetypes
import sqlite3
import threading
import time
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
DATA = ROOT / "data"
DB = DATA / "vault.sqlite3"
MAX_BODY = 15 * 1024 * 1024
MODEL_ID = "MF21377197/vit-small-patch16-224-finetuned-Cifar10"
MODEL_REVISION = "ff3c9332ba8094d9ed467a959eb683647f87127d"
LABELS = ("airplane", "automobile", "bird", "cat", "deer", "dog", "frog", "horse", "ship", "truck")
SAMPLES = (
    ("Coastal flight", "airplane", "airplane", ["sky", "travel", "aviation"]),
    ("Harbor at dusk", "ship", "ship", ["ocean", "sailing", "water"]),
    ("Garden visitor", "bird", "bird", ["nature", "wildlife", "garden"]),
    ("Desert drive", "automobile", "automobile", ["road", "travel", "car"]),
    ("Alpine silhouette", "deer", "deer", ["nature", "wildlife", "mountain"]),
    ("Meadow runner", "horse", "horse", ["nature", "animal", "field"]),
)


@contextmanager
def connect():
    connection = sqlite3.connect(DB, timeout=15)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize():
    DATA.mkdir(exist_ok=True)
    with connect() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS images (
                id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL,
                tags TEXT NOT NULL, predictions TEXT NOT NULL, embedding TEXT,
                image BLOB, asset TEXT, created TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
        """)
        if not db.execute("SELECT 1 FROM settings WHERE key='seeded'").fetchone():
            for name, category, asset, tags in SAMPLES:
                db.execute("INSERT INTO images VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (
                    "sample-" + asset, name, category, json.dumps(tags), "[]", None,
                    None, "/static/art/" + asset + ".svg", "2025-01-01T12:00:00+00:00"))
            db.execute("INSERT INTO settings VALUES ('seeded', '1')")


def public_image(row):
    return {"id": row["id"], "name": row["name"], "category": row["category"],
            "tags": json.loads(row["tags"]), "predictions": json.loads(row["predictions"]),
            "url": row["asset"] or "/api/images/" + row["id"] + "/content",
            "sample": bool(row["asset"]), "created": row["created"]}


def cosine(a, b):
    if not a or not b or len(a) != len(b):
        return 0.0
    denominator = math.sqrt(sum(x*x for x in a) * sum(x*x for x in b))
    return sum(x*y for x, y in zip(a, b)) / denominator if denominator else 0.0


class VisionModel:
    """Load the pretrained model on first use. Store normalized CLS embeddings."""
    def __init__(self):
        self.processor = None
        self.model = None
        self.lock = threading.Lock()

    @property
    def loaded(self):
        return self.model is not None

    def analyze(self, raw):
        try:
            from PIL import Image, ImageOps
        except ImportError as exc:
            raise RuntimeError("Install dependencies with pip install -r requirements.txt.") from exc
        try:
            with Image.open(io.BytesIO(raw)) as source:
                if source.format not in {"JPEG", "PNG", "WEBP"}:
                    raise ValueError("Please use a JPEG, PNG or WebP image.")
                if source.width * source.height > 40_000_000:
                    raise ValueError("Image exceeds the 40 megapixel limit.")
                image = ImageOps.exif_transpose(source).convert("RGB")
                image.thumbnail((2048, 2048))
        except (OSError, SyntaxError) as exc:
            raise ValueError("The file could not be read as an image.") from exc
        with self.lock:
            try:
                import torch
                from transformers import AutoImageProcessor, ViTForImageClassification
                if self.model is None:
                    processor = AutoImageProcessor.from_pretrained(MODEL_ID, revision=MODEL_REVISION, use_fast=False)
                    model = ViTForImageClassification.from_pretrained(MODEL_ID, revision=MODEL_REVISION, use_safetensors=True)
                    model.eval()
                    labels = tuple(str(model.config.id2label[i]).lower() for i in range(model.config.num_labels))
                    if set(labels) != set(LABELS):
                        raise RuntimeError("The model labels must match CIFAR-10.")
                    self.labels = labels
                    self.processor, self.model = processor, model
                inputs = self.processor(images=image, return_tensors="pt")
                with torch.inference_mode():
                    output = self.model(**inputs, output_hidden_states=True)
                    probabilities = output.logits.softmax(dim=-1)[0]
                    if probabilities.numel() != len(LABELS):
                        raise RuntimeError("The model must have ten CIFAR-10 output classes.")
                    values, indices = probabilities.topk(3)
                    vector = output.hidden_states[-1][0, 0].float()
                    vector = torch.nn.functional.normalize(vector, dim=0).tolist()
                    predictions = [{"label": self.labels[int(i)], "score": float(v)}
                                   for v, i in zip(values, indices)]
            except Exception as exc:
                raise RuntimeError("Could not load or run the ViT model. Check dependencies and internet access for the first download.") from exc
        result = io.BytesIO()
        image.save(result, format="JPEG", quality=90, optimize=True)
        return predictions, vector, result.getvalue()


model = VisionModel()
pending = {}
pending_lock = threading.Lock()


def add_pending(name, predictions, vector, image):
    token = uuid.uuid4().hex
    with pending_lock:
        now = time.time()
        for key in list(pending):
            if now - pending[key][0] > 900:
                del pending[key]
        if len(pending) >= 32:
            del pending[min(pending, key=lambda k: pending[k][0])]
        pending[token] = (now, name, predictions, vector, image)
    return token


class Handler(BaseHTTPRequestHandler):
    def send_data(self, status, content, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def json(self, status, value):
        self.send_data(status, json.dumps(value).encode(), "application/json; charset=utf-8")

    def read_json(self):
        size = int(self.headers.get("Content-Length", "0"))
        if size <= 0 or size > MAX_BODY:
            raise ValueError("Request is empty or exceeds the 15 MB limit.")
        return json.loads(self.rfile.read(size))

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/status":
            return self.json(200, {"model": MODEL_ID, "loaded": model.loaded, "labels": LABELS})
        if path == "/api/images":
            with connect() as db:
                rows = db.execute("SELECT * FROM images ORDER BY created DESC, name").fetchall()
            return self.json(200, [public_image(row) for row in rows])
        parts = path.strip("/").split("/")
        if len(parts) == 4 and parts[:2] == ["api", "images"] and parts[3] == "content":
            with connect() as db:
                row = db.execute("SELECT image FROM images WHERE id=?", (parts[2],)).fetchone()
            if row and row["image"]:
                return self.send_data(200, row["image"], "image/jpeg")
            return self.json(404, {"error": "Image not found."})
        if len(parts) == 4 and parts[:2] == ["api", "images"] and parts[3] == "similar":
            with connect() as db:
                rows = db.execute("SELECT * FROM images").fetchall()
            target = next((r for r in rows if r["id"] == parts[2]), None)
            if not target:
                return self.json(404, {"error": "Image not found."})
            def similarity(row):
                if target["embedding"] and row["embedding"]:
                    return cosine(json.loads(target["embedding"]), json.loads(row["embedding"]))
                a, b = set(json.loads(target["tags"])), set(json.loads(row["tags"]))
                return (1.0 if row["category"] == target["category"] else 0.0) + len(a & b) / max(1, len(a | b))
            ranked = sorted((r for r in rows if r["id"] != target["id"]), key=similarity, reverse=True)
            return self.json(200, [{**public_image(r), "similarity": round(similarity(r), 3)}
                                   for r in ranked[:12] if similarity(r) > 0])
        relative = "index.html" if path == "/" else path.removeprefix("/static/") if path.startswith("/static/") else ""
        file = (STATIC / relative).resolve()
        if relative and file.is_relative_to(STATIC.resolve()) and file.is_file():
            return self.send_data(200, file.read_bytes(), mimetypes.guess_type(file.name)[0] or "application/octet-stream")
        self.json(404, {"error": "Not found."})

    def do_POST(self):
        try:
            data = self.read_json()
            path = urlparse(self.path).path
            if path == "/api/analyze":
                raw = base64.b64decode(data.get("image", ""), validate=True)
                name = str(data.get("name", "Untitled image")).strip()[:120] or "Untitled image"
                if not raw:
                    raise ValueError("Choose an image first.")
                predictions, vector, image = model.analyze(raw)
                token = add_pending(name, predictions, vector, image)
                return self.json(200, {"token": token, "predictions": predictions})
            if path == "/api/images":
                with pending_lock:
                    item = pending.pop(str(data.get("token", "")), None)
                if not item or time.time() - item[0] > 900:
                    raise ValueError("Analysis expired. Please analyze the image again.")
                _, name, predictions, vector, image = item
                name = str(data.get("name", name)).strip()[:120] or name
                category = predictions[0]["label"]
                tags = [category]
                image_id = uuid.uuid4().hex
                created = datetime.now(timezone.utc).isoformat()
                with connect() as db:
                    db.execute("INSERT INTO images VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (
                        image_id, name, category, json.dumps(tags), json.dumps(predictions),
                        json.dumps(vector), image, None, created))
                    row = db.execute("SELECT * FROM images WHERE id=?", (image_id,)).fetchone()
                return self.json(201, public_image(row))
            return self.json(404, {"error": "Not found."})
        except (ValueError, TypeError, AttributeError, binascii.Error) as exc:
            return self.json(400, {"error": str(exc)})
        except RuntimeError as exc:
            return self.json(503, {"error": str(exc)})

    def do_DELETE(self):
        parts = urlparse(self.path).path.strip("/").split("/")
        if len(parts) != 3 or parts[:2] != ["api", "images"]:
            return self.json(404, {"error": "Not found."})
        with connect() as db:
            changed = db.execute("DELETE FROM images WHERE id=?", (parts[2],)).rowcount
        return self.json(200 if changed else 404, {"deleted": bool(changed)})

    def do_PATCH(self):
        parts = urlparse(self.path).path.strip("/").split("/")
        if len(parts) != 3 or parts[:2] != ["api", "images"]:
            return self.json(404, {"error": "Not found."})
        try:
            data = self.read_json()
            name = str(data.get("name", "")).strip()[:120]
            tags = data.get("tags", [])
            if not name or not isinstance(tags, list):
                raise ValueError("A name and a list of tags are required.")
            tags = list(dict.fromkeys(str(tag).strip().lower()[:32] for tag in tags if str(tag).strip()))[:12]
            with connect() as db:
                changed = db.execute("UPDATE images SET name=?, tags=? WHERE id=?",
                                     (name, json.dumps(tags), parts[2])).rowcount
                if not changed:
                    return self.json(404, {"error": "Image not found."})
                row = db.execute("SELECT * FROM images WHERE id=?", (parts[2],)).fetchone()
            return self.json(200, public_image(row))
        except (ValueError, TypeError, AttributeError) as exc:
            return self.json(400, {"error": str(exc)})


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run Vision Vault locally")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    initialize()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"Vision Vault is running at http://127.0.0.1:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
