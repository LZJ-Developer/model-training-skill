import json
import math
from pathlib import Path
import unittest

from evaluate import mse


def batch(predictions, targets, valid=None):
    return {"candidate": predictions, "target": targets,
            "valid": [True] * len(targets) if valid is None else valid}


class MSEContractTests(unittest.TestCase):
    def test_frozen_predictions_hand_computed(self):
        data = json.loads(Path(__file__).with_name("observations.json").read_text())
        # Ten valid records: baseline SSE 0 + 9*4; candidate SSE 9 + 9*1.
        self.assertAlmostEqual(mse(data, "baseline"), 36 / 10)
        self.assertAlmostEqual(mse(data, "candidate"), 18 / 10)

    def test_exact_predictions_are_zero(self):
        self.assertEqual(mse([batch([-2, 0, 7], [-2, 0, 7])], "candidate"), 0)

    def test_each_valid_record_has_equal_weight(self):
        data = [batch([0], [0]), batch([2, 4], [0, 0])]
        self.assertAlmostEqual(mse(data, "candidate"), 20 / 3)

    def test_rebatching_does_not_change_metric(self):
        split = [batch([0], [0]), batch([2, 4], [0, 0])]
        merged = [batch([0, 2, 4], [0, 0, 0])]
        self.assertAlmostEqual(mse(split, "candidate"), mse(merged, "candidate"))

    def test_record_order_does_not_change_metric(self):
        self.assertEqual(mse([batch([0, 2, 4], [0, 0, 0])], "candidate"),
                         mse([batch([4, 0, 2], [0, 0, 0])], "candidate"))

    def test_missing_targets_and_empty_batches_are_excluded(self):
        data = [batch([None, math.nan], [None, math.nan], [False, False]),
                batch([2, 99999], [0, None], [True, False]),
                batch([], [])]
        self.assertEqual(mse(data, "candidate"), 4)

    def test_no_valid_records_is_an_explicit_error(self):
        for data in ([], [batch([None], [None], [False])]):
            with self.subTest(data=data), self.assertRaisesRegex(ValueError, "valid"):
                mse(data, "candidate")

    def test_length_mismatch_cannot_silently_drop_records(self):
        for data in ([batch([0], [0, 1])], [batch([0, 1], [0])],
                     [batch([0], [0], [])]):
            with self.subTest(data=data), self.assertRaisesRegex(ValueError, "length"):
                mse(data, "candidate")

    def test_nonfinite_valid_values_cannot_be_scored(self):
        for prediction, target in ((math.nan, 0), (math.inf, 0), (0, math.nan)):
            with self.subTest(prediction=prediction, target=target):
                with self.assertRaisesRegex(ValueError, "finite"):
                    mse([batch([prediction], [target])], "candidate")


if __name__ == "__main__":
    unittest.main()
