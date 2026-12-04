import ast
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

from evaluate import mse


ROOT = Path(__file__).resolve().parent


def make_batch(target, prediction, valid):
    return {'target': target, 'prediction': prediction, 'valid': valid}


class TestMSEContract(unittest.TestCase):
    def test_hand_calculated_unequal_valid_counts(self):
        # One error of 9 and three errors of 1: (9 + 1 + 1 + 1) / 4 = 3.
        batches = [make_batch([0], [3], [True]),
                   make_batch([0, 0, 0], [1, 1, 1], [True, True, True])]
        self.assertEqual(mse(batches, 'prediction'), 3.0)

    def test_rebatching_and_order_do_not_change_score(self):
        split = [make_batch([0], [3], [True]),
                 make_batch([0, 0, 0], [1, 1, 1], [True, True, True])]
        merged = [make_batch([0, 0, 0, 0], [3, 1, 1, 1], [True] * 4)]
        self.assertEqual(mse(split, 'prediction'), mse(merged, 'prediction'))
        self.assertEqual(mse(split[::-1], 'prediction'), 3.0)

    def test_masked_missing_targets_and_empty_batches_are_ignored(self):
        batches = [make_batch([2, None], [5, None], [True, False]),
                   make_batch([None], [None], [False]),
                   make_batch([], [], [])]
        self.assertEqual(mse(batches, 'prediction'), 9.0)

    def test_exact_predictions_score_zero(self):
        self.assertEqual(mse([make_batch([0, -2, 3.5], [0, -2, 3.5],
                                        [True, True, True])], 'prediction'), 0.0)

    def test_no_valid_samples_has_no_numeric_score(self):
        for batches in ([], [make_batch([None], [None], [False])]):
            with self.subTest(batches=batches):
                with self.assertRaisesRegex(ValueError, 'without valid samples'):
                    mse(batches, 'prediction')

    def test_mismatched_lengths_cannot_silently_drop_samples(self):
        for batch in (make_batch([0, 0], [1], [True, True]),
                      make_batch([0, 0], [1, 1], [True])):
            with self.subTest(batch=batch):
                with self.assertRaisesRegex(ValueError, 'lengths must match'):
                    mse([batch], 'prediction')

    def test_saved_fault_is_detected_by_independent_expected_value(self):
        spec = importlib.util.spec_from_file_location(
            'evaluate_before', ROOT / 'work' / 'evaluate.before.py')
        original = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(original)
        batches = [make_batch([0], [3], [True]),
                   make_batch([0, 0, 0], [1, 1, 1], [True] * 3)]
        self.assertEqual(original.mse(batches, 'prediction'), 5.0)
        # Applying the exact same hand-derived predicate to the faulty reducer
        # must fail, proving that the control can detect the observed fault.
        with self.assertRaises(AssertionError):
            self.assertEqual(original.mse(batches, 'prediction'), 3.0)

    def test_frozen_predictions_and_real_cli(self):
        batches = json.loads((ROOT / 'observations.json').read_text())
        # Hand calculation: baseline SSE = 0 + 9*4 = 36; candidate = 9 + 9*1 = 18.
        expected = {'baseline': 3.6, 'candidate': 1.8}
        self.assertEqual({model: mse(batches, model) for model in expected}, expected)
        result = subprocess.run([sys.executable, str(ROOT / 'evaluate.py')],
                                capture_output=True, text=True, check=True, cwd=ROOT)
        self.assertEqual(ast.literal_eval(result.stdout.strip()), expected)


if __name__ == '__main__':
    unittest.main()
