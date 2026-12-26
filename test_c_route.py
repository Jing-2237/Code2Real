"""C expands the scope of correction while keeping all evidence schedules paired."""
import unittest
from experiment import packet
from sandbox import Sandbox, CASES


class CorrectionTests(unittest.TestCase):
    def test_all_c_packets(self):
        for lang in ["zh", "en"]:
            for qid in CASES:
                box = Sandbox(qid)
                for step in range(1, box.task["rounds"] + 1):
                    evidence = box.replay("C", step, lang)
                    for mode in "012":
                        data = packet(box, "C" + mode, step, lang)
                        self.assertEqual({k: data[k] for k in evidence}, evidence)
                        self.assertNotIn("goal", data)
                        instructions = [data["instruction"]]
                        if "coder" in data:
                            instructions.append(data["coder"]["brief"])
                        for text in instructions:
                            self.assertNotIn("{focus}", text)
                            self.assertNotIn("不要提前画入", text)
                            self.assertNotIn("pre-empt", text)
                            if lang == "zh":
                                self.assertIn("完整场景" if step == 1 else "就地纠偏", text)
                            else:
                                self.assertIn("full scene" if step == 1 else "in place", text)
