import unittest
from unittest.mock import patch

from score import micro_form, micro_score


class MicroScoreTests(unittest.TestCase):
    def setUp(self):
        items = [{"id": f"M{i:02}", "name": "框边", "check": "侧边是否收窄",
                  "box": [10, 20, 30, 40], "image": "I01"} for i in range(1, 5)]
        mock_read = patch("score.read", return_value=items)
        mock_read.start()
        self.addCleanup(mock_read.stop)
        self.ballot = micro_form("Q01")
        self.rows = self.ballot["micro"]

    def evaluate(self):
        return micro_score("Q01", self.ballot)

    def test_scores_and_coverage(self):
        for row, value in zip(self.rows, [0, .5, 1, "NA"]):
            row["score"] = value
        self.rows[-1].update(na_type="occlusion", reason="前柱遮住了框边。")
        result = self.evaluate()
        self.assertEqual((result["micro_percent"], result["coverage_percent"]), (50, 75))
        self.assertEqual(result["exclusions"][0]["id"], "M04")

    def test_no_assessable_items(self):
        for row in self.rows:
            row.update(score="NA", na_type="scale", reason="成图中该框边不足一像素宽。")
        result = self.evaluate()
        self.assertIsNone(result["micro_percent"])
        self.assertEqual(result["coverage_percent"], 0)

    def test_invalid_entries(self):
        for row in self.rows:
            row["score"] = 1
        for change in ({"score": True}, {"score": .25}, {"score": None},
                       {"score": "NA", "na_type": "scale", "reason": " "},
                       {"score": "NA", "na_type": "unknown", "reason": "看不清"},
                       {"id": "M99"}):
            with self.subTest(change=change), patch.dict(self.rows[0], change):
                with self.assertRaises(ValueError):
                    self.evaluate()


if __name__ == "__main__":
    unittest.main()
