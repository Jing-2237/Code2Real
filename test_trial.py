"""Round-controller integration tests. Generated fixtures stand in for external model output."""
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw
from sandbox import ROOT, read
from trial import apply_input, start


class TrialTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.run = self.root / "trial"
        self.sketch = self.root / "sketch.png"
        sketch = Image.new("RGB", (80, 64), "white")
        ImageDraw.Draw(sketch).line((3, 3, 75, 55), fill="black")
        sketch.save(self.sketch)

    def render(self, step):
        image = Image.new("RGB", (70 + step, 64), (50, 110, 75))
        ImageDraw.Draw(image).line((2, 3, 40, 45), fill="red", width=4)
        path = self.root / f"R{step}.jpg"
        image.save(path)
        return path

    def test_actual_photo_feedback(self):
        import numpy as np
        demo = ROOT / "examples/Q03-B2"
        start(self.run, "Q03", "B2")
        apply_input(self.run, ROOT / "reference/Q03/stages/B1.png", "guide")
        self.assertFalse((self.run / "round-02").exists())
        apply_input(self.run, demo / "r1.png", "accept")
        second = self.run / "round-02"
        with self.assertRaises((ValueError, UnicodeError)):
            apply_input(self.run, ROOT / "reference/Q03/stages/B2.png", "guide")
        apply_input(self.run, demo / "marks.json", "guide")
        with Image.open(second / "coder/previous.png") as base, \
             Image.open(second / "renderer/guide.png") as guide, \
             Image.open(second / "layer.png") as layer, Image.open(demo / "guide.png") as archived:
            delta = np.any(np.asarray(base) != np.asarray(guide), axis=2)
            self.assertEqual(delta.sum(), 1420)
            self.assertTrue(np.array_equal(delta, np.asarray(layer)[:, :, 3] > 0))
            self.assertEqual(guide.tobytes(), archived.tobytes())
        state = apply_input(self.run, demo / "r2.png", "accept")
        self.assertEqual((state["round"], state["phase"]), (3, "coder"))
        self.assertEqual((self.run / "round-03/coder/previous.png").read_bytes(),
                         (second / "render.png").read_bytes())
        self.assertNotEqual((self.run / "round-03/coder/previous.png").read_bytes(),
                            (second / "renderer/guide.png").read_bytes())

    def test_recursive(self):
        start(self.run, "Q03", "B2", "en")
        state = read(self.run / "state.json")
        step = 0
        while state["phase"] != "done":
            step += 1
            folder = self.run / f"round-{step:02d}"
            self.assertFalse((self.run / f"round-{step + 1:02d}").exists())
            self.assertFalse((folder / "renderer").exists())
            if step == 1:
                self.assertFalse((folder / "coder" / "previous.png").exists())
                guide = self.sketch
            else:
                previous = folder / "coder" / "previous.png"
                self.assertEqual(previous.read_bytes(),
                                 (self.run / f"round-{step - 1:02d}" / "render.png").read_bytes())
                canvas = read(folder / "coder" / "input.json")["canvas"]
                self.assertEqual(canvas["width"], 70 + step - 1)
                guide = self.root / "marks.json"
                guide.write_text(json.dumps([dict(name="dot", type="dot", points=[[8, 8]],
                                                   color="#ff00ff", width=2)]))
            apply_input(self.run, guide, "guide")
            view = folder / "renderer"
            self.assertNotIn("coder", read(view / "input.json"))
            self.assertFalse((view / "previous.png").exists())
            with self.assertRaises(ValueError):
                apply_input(self.run, view / "guide.png", "accept")
            if step > 1:
                with Image.open(view / "guide.png") as guided, Image.open(previous) as base:
                    self.assertEqual(guided.getpixel((8, 8)), (255, 0, 255))
                    self.assertEqual(guided.getpixel((0, 0)), base.getpixel((0, 0)))
            state = apply_input(self.run, self.render(step), "accept")
        self.assertEqual(len(state["renders"]), step)
        with self.assertRaises(ValueError):
            apply_input(self.run, self.render(9), "accept")

    def test_no_code_and_first_only(self):
        for condition in ("B0", "C1", "D1"):
            run = self.root / condition
            start(run, "Q03", condition)
            if condition.endswith("1"):
                apply_input(run, self.sketch, "guide")
            state = apply_input(run, self.render(1), "accept")
            self.assertEqual(state["phase"], "renderer")
            self.assertTrue((run / "round-02/renderer/previous.png").is_file())
            self.assertFalse((run / "round-02/coder").exists())
            (run / "round-01/render.png").write_bytes(b"edited")
            with self.assertRaisesRegex(ValueError, "checksum"):
                apply_input(run, self.render(2), "accept")

    def test_baselines_and_empty(self):
        for condition in ("text", "images"):
            run = self.root / condition
            start(run, "Q03", condition)
            with self.assertRaises(ValueError):
                start(run, "Q03", "B2")
            view = run / "round-01/renderer"
            inp = read(view / "input.json")
            self.assertEqual(len(inp["images"]), 0 if condition == "text" else 3)
            blank = self.root / "blank.png"
            Image.new("RGB", (64, 64)).save(blank)
            with self.assertRaises(ValueError):
                apply_input(run, blank, "accept")
            if inp["images"]:
                with self.assertRaises(ValueError):
                    apply_input(run, view / inp["images"][0]["file"], "accept")
            self.assertEqual(apply_input(run, self.render(1), "accept")["phase"], "done")


if __name__ == "__main__":
    unittest.main()
