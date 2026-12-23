"""Optional real-model smoke test. Set VISION_VAULT_MODEL_TEST=1 to run."""
import io
import os
import unittest

from app import VisionModel


@unittest.skipUnless(os.environ.get("VISION_VAULT_MODEL_TEST") == "1", "Real model test is opt-in")
class ModelIntegrationTest(unittest.TestCase):
    def test_classification_and_embedding(self):
        from PIL import Image, ImageDraw
        image = Image.new("RGB", (320, 240), "#82b6cf")
        ImageDraw.Draw(image).ellipse((70, 40, 250, 210), fill="#d85b39")
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        model = VisionModel()
        predictions, vector, jpeg = model.analyze(buffer.getvalue())
        self.assertTrue(model.loaded)
        self.assertEqual(len(predictions), 3)
        self.assertEqual(len(vector), 384)
        self.assertAlmostEqual(sum(x*x for x in vector), 1.0, places=4)
        self.assertTrue(jpeg.startswith(b"\xff\xd8"))
