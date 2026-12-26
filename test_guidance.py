import json
from pathlib import Path
import tempfile
import unittest

from PIL import Image

from guidance import compose, load_marks


class GuidanceTests(unittest.TestCase):
    def setUp(self):
        self.base = Image.new("RGB", (64, 48), "#314055")
        self.mark = dict(name="edge", type="line", points=[[1, 2], [20, 1], [30, 12]],
                         color="#ffffff", width=2)

    def test_composite(self):
        original = self.base.tobytes()
        dot = dict(self.mark, type="dot", points=[[51, 40]], color="#ff0011", width=3)
        layer, guided = compose(self.base, [self.mark, dot])
        self.assertEqual(layer.mode, "RGBA")
        self.assertEqual(guided.mode, "RGB")
        self.assertEqual(self.base.tobytes(), original)
        self.assertEqual(guided.getpixel((51, 40)), (255, 0, 17))
        self.assertEqual(guided.getpixel((20, 1)), (255, 255, 255))
        for y in range(self.base.height):
            for x in range(self.base.width):
                r, g, b, a = layer.getpixel((x, y))
                self.assertEqual(guided.getpixel((x, y)), (r, g, b) if a else self.base.getpixel((x, y)))

    def test_validation(self):
        variants = [dict(points=[[0, 0]]), dict(points=[[2, 0], [2, 0]]),
                    dict(points=[[0, 0], [64, 2]]), dict(points=[[float("inf"), 2]]),
                    dict(points=[[False, 2]]), dict(points=[[1, 2, 3]]), dict(extra=1),
                    dict(type="fill"), dict(width=0), dict(width=50), dict(width=True),
                    dict(name=" "), dict(color="#fff"), dict(color="#314055")]
        for changes in variants:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                compose(self.base, [dict(self.mark, **changes)])
        with self.assertRaises(ValueError):
            compose(self.base, [])
        with self.assertRaises(ValueError):
            compose(self.base.convert("RGBA"), [self.mark])
        block = [dict(self.mark, points=[[0, y], [20, y]], width=1) for y in range(12)]
        with self.assertRaises(ValueError):
            compose(self.base, block)

    def test_json_only(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "marks.json"
            path.write_text(json.dumps([self.mark]), encoding="utf-8")
            self.assertEqual(load_marks(path), [self.mark])
            path.write_text("marks = []", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_marks(path)


if __name__ == "__main__":
    unittest.main()
