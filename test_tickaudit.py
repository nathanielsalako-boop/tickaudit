import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from tickaudit import audit, main


def check(values, **kwargs):
    data = "t\n" + "\n".join(map(str, values))
    return audit(io.StringIO(data), "t", 10, **kwargs)


class AuditTests(unittest.TestCase):
    def test_tolerance_is_inclusive(self):
        self.assertEqual(check([0, 9, 20], tolerance=1)["anomalies"], 0)

    def test_all_categories_and_limit(self):
        report = check([0, 0, -1, 4, 20], limit=1)
        self.assertEqual(report["counts"], dict(duplicate=1, backward=1, early=1, late=1))
        self.assertEqual(report["examples"], [dict(line=3, kind="duplicate", delta=0)])

    def test_integer_precision(self):
        self.assertEqual(check([10**18, 10**18 + 10])["anomalies"], 0)

    def test_bom_quoted_field_and_blank_line(self):
        data = '\ufeffs,t\n"a,b",0\n\nc,20\n'
        self.assertEqual(audit(io.StringIO(data), "t", 10)["examples"][0]["line"], 4)

    def test_multiline_field_uses_last_physical_line(self):
        data = 'note,time_ms\nstart,0\n"two\nlines",20\nend,30\n'
        report = audit(io.StringIO(data), "time_ms", 10)
        self.assertEqual(report["samples"], 3)
        self.assertEqual(report["anomalies"], 1)
        self.assertEqual(report["examples"], [dict(line=4, kind="late", delta=20)])

    def test_invalid_input(self):
        for data in ["", "t\n1", "s\n1\n2", "t,t\n1,2", "t\n1,2", "t\n1\nx"]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                audit(io.StringIO(data), "t", 10)

    def test_invalid_options(self):
        for opts in [dict(tolerance=10), dict(tolerance=-1), dict(limit=-1)]:
            with self.assertRaises(ValueError):
                check([0, 10], **opts)

    def test_json_stdin_and_status(self):
        for end, status in [(10, 0), (12, 1)]:
            with patch("sys.stdin", io.StringIO(f"time_ms\n0\n{end}")), redirect_stdout(io.StringIO()) as buf:
                self.assertEqual(main(["-", "--period", "10", "--json"]), status)
                self.assertEqual(json.loads(buf.getvalue())["anomalies"], status)


if __name__ == "__main__":
    unittest.main()
