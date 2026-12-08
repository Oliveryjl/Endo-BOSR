import contextlib
from dataclasses import replace
import io
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from bosr_audit import Raster, audit_result, audit_timeline, infer_video, predict_support, NotReleasedError
from bosr_audit.cli import main
from bosr_audit.io import read_raster


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.a = Raster(3, 1, 3, (10, 20, 30, 0, 0, 0, 40, 50, 60))
        self.b = replace(self.a, values=(10, 20, 30, 12, 13, 14, 40, 50, 60))
        self.m = Raster(3, 1, 1, (0, 255, 0))
        self.s = Raster(3, 1, 1, (0, 255, 255))

    def audit(self, **kwargs):
        args = dict(observed=self.a, restored=self.b, occupancy=self.m, support=self.s)
        return audit_result(**{**args, **kwargs})

    def test_containment_and_identity_pass(self):
        result = self.audit()
        self.assertTrue(result.passed)
        self.assertEqual(result.extra_support_pixels, 1)
        self.assertEqual(result.outside_support_pixels, 1)

    def test_one_channel_change_is_detected(self):
        b = replace(self.b, values=(10, 20, 31, 12, 13, 14, 40, 50, 60))
        result = self.audit(restored=b)
        self.assertFalse(result.passed)
        self.assertEqual(result.changed_outside_support, 1)
        self.assertEqual(result.max_outside_channel_error, 1)

    def test_missing_occupancy_detected(self):
        result = self.audit(support=replace(self.s, values=(0, 0, 255)))
        self.assertFalse(result.passed)
        self.assertEqual(result.occupancy_not_authorized, 1)

    def test_inside_changes_are_allowed(self):
        self.assertTrue(self.audit(restored=replace(self.b, values=(10, 20, 30, 255, 1, 2, 1, 2, 3))).passed)

    def test_empty_masks_identity(self):
        empty = replace(self.m, values=(0, 0, 0))
        self.assertTrue(self.audit(restored=self.a, occupancy=empty, support=empty).passed)

    def test_full_support_is_vacuous(self):
        result = self.audit(support=replace(self.s, values=(255, 255, 255)))
        self.assertTrue(result.to_dict()["outside_test_vacuous"])

    def test_soft_mask_rejected(self):
        with self.assertRaises(ValueError): self.audit(support=replace(self.s, values=(0, 128, 255)))

    def test_shape_mismatch_rejected(self):
        with self.assertRaises(ValueError): self.audit(restored=Raster(1, 3, 3, self.b.values))

    def test_mask_shape_rejected(self):
        with self.assertRaises(ValueError): self.audit(support=Raster(1, 3, 1, self.s.values))

    def test_rgb_mask_rejected(self):
        with self.assertRaises(ValueError): self.audit(support=self.a)

    def test_non_rgb_image_rejected(self):
        with self.assertRaises(ValueError): self.audit(observed=self.m)

    def test_invalid_dimensions(self):
        for shape in [(0, 1, 3), (-1, 1, 3), (True, 1, 3), (1.0, 1, 3)]:
            with self.subTest(shape=shape), self.assertRaises(ValueError): Raster(*shape, ())

    def test_sample_length(self):
        with self.assertRaises(ValueError): Raster(1, 1, 3, (1,))

    def test_uint8_samples(self):
        for value in [-1, 256, .5, True]:
            with self.subTest(value=value), self.assertRaises(ValueError): Raster(1, 1, 1, (value,))

    def test_mutable_samples_rejected(self):
        with self.assertRaises(ValueError): Raster(1, 1, 1, [0])

    def test_current_and_past_pass(self):
        self.assertTrue(audit_timeline(12, [9, 10, 12])["passed"])

    def test_current_only_pass(self):
        self.assertTrue(audit_timeline(0, [0])["passed"])

    def test_future_detected(self):
        result = audit_timeline(12, [11, 12, 13])
        self.assertFalse(result["passed"])
        self.assertEqual(result["future_indices"], [13])

    def test_current_required(self):
        self.assertFalse(audit_timeline(12, [10, 11])["passed"])

    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError): audit_timeline(12, [10, 10, 12])

    def test_unordered_rejected(self):
        with self.assertRaises(ValueError): audit_timeline(12, [12, 11])

    def test_empty_trace_rejected(self):
        with self.assertRaises(ValueError): audit_timeline(12, [])

    def test_trace_types(self):
        for indices in [[True], [1.0], [-1]]:
            with self.subTest(indices=indices), self.assertRaises(ValueError): audit_timeline(12, indices)

    def test_invalid_current(self):
        for value in [-1, True, 1.5]:
            with self.subTest(value=value), self.assertRaises(ValueError): audit_timeline(value, [0])

    def test_reserved_apis_fail_explicitly(self):
        for api in [predict_support, infer_video]:
            with self.subTest(api=api.__name__), self.assertRaises(NotReleasedError): api(None)

    def test_json_example(self):
        images = [read_raster(ROOT / "examples" / (name + ".json")) for name in ["observed", "restored", "occupancy", "support"]]
        self.assertTrue(audit_result(*images).passed)

    def test_lossy_reader_rejected(self):
        with self.assertRaises(ValueError): read_raster("not-used.jpg")

    def test_cli_success(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output): code = main(["trace", "--current", "2", "--evidence", "0", "1", "2"])
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(output.getvalue())["passed"])

    def test_cli_failed_contract(self):
        with contextlib.redirect_stdout(io.StringIO()): code = main(["trace", "--current", "1", "--evidence", "1", "2"])
        self.assertEqual(code, 2)

    def test_cli_invalid_input(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
            main(["trace", "--current", "1", "--evidence", "1", "1"])
        self.assertEqual(caught.exception.code, 2)


if __name__ == "__main__": unittest.main()
