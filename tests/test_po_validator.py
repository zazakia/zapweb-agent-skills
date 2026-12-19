import copy
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from po_validator import validate  # noqa: E402

SAMPLE = json.loads(
    (pathlib.Path(__file__).resolve().parents[1] / "examples" / "sample_po.json")
    .read_text(encoding="utf-8")
)


class TestPoValidator(unittest.TestCase):
    def test_sample_is_consistent(self):
        errors, _warnings = validate(copy.deepcopy(SAMPLE))
        self.assertEqual(errors, [])

    def test_line_math_mismatch_is_error(self):
        po = copy.deepcopy(SAMPLE)
        po["line_items"][0]["amount"] = 9999.0
        errors, _ = validate(po)
        self.assertTrue(any("line 1" in e for e in errors))

    def test_total_mismatch_is_error(self):
        po = copy.deepcopy(SAMPLE)
        po["total"] = 20000.0
        errors, _ = validate(po)
        self.assertTrue(errors)

    def test_low_confidence_is_warning_not_error(self):
        po = copy.deepcopy(SAMPLE)
        po["line_items"][0]["confidence"] = 0.5
        errors, warnings = validate(po)
        self.assertEqual(errors, [])
        self.assertTrue(any("confidence" in w for w in warnings))

    def test_missing_total_is_error(self):
        po = copy.deepcopy(SAMPLE)
        po["total"] = None
        errors, _ = validate(po)
        self.assertTrue(any("total" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
