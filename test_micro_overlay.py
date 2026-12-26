"""已有第二轮渲染上的像素对照，单独检查，不推进实验轮次。"""
import unittest
from PIL import Image, ImageChops
from sandbox import ROOT, read
from guidance import compose


class MicroOverlay(unittest.TestCase):
    def test_eave_marks(self):
        example = ROOT / "examples" / "Q03-detail"
        marks = read(example / "marks.json")
        self.assertEqual(len(marks), 22)
        self.assertTrue(all(m["width"] == 1 for m in marks))
        with Image.open(ROOT / "examples" / "Q03-B2" / "r2.png") as src:
            base = src.convert("RGB")
        layer, guide = compose(base, marks)
        for image, name in [(layer, "layer.png"), (guide, "guide.png")]:
            with Image.open(example / name) as saved:
                self.assertEqual(image.tobytes(), saved.tobytes())
        changed = ImageChops.difference(guide, base)
        self.assertEqual(changed.getbbox(), (887, 392, 953, 410))
        extent = changed.crop(changed.getbbox())
        count = sum(any(extent.getpixel((x, y)))
                    for y in range(extent.height) for x in range(extent.width))
        self.assertEqual(count, 66)
