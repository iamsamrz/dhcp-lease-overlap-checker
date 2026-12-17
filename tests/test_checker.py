import csv
import io
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]


def check(path, start="192.0.2.50", end="192.0.2.150"):
    return subprocess.run(
        [sys.executable, str(ROOT / "checker.py"), str(path), "--subnet", "192.0.2.0/24",
         "--pool-start", start, "--pool-end", end],
        capture_output=True, text=True,
    )


class CheckerTests(unittest.TestCase):
    def test_cutover_report(self):
        result = check(ROOT / "examples/cutover.csv")
        self.assertEqual(result.returncode, 1, result.stderr)
        rows = list(csv.DictReader(io.StringIO(result.stdout)))
        self.assertEqual([(r["name"], r["status"], r["issues"]) for r in rows], [
            ("lab-switch", "review", "dynamic_pool_overlap"),
            ("lab-router", "ok", ""),
            ("lab-printer", "review", "duplicate_ip"),
            ("lab-scanner", "review", "duplicate_ip"),
            ("lab-terminal", "review", "dynamic_pool_overlap"),
            ("other-site-device", "review", "outside_subnet"),
        ])

    def test_clean_assignments_and_malformed_csv(self):
        with TemporaryDirectory() as directory:
            fixture = Path(directory) / "assignments.csv"
            fixture.write_text("kind,name,ip\nstatic,router,192.0.2.1\n", encoding="utf-8")
            self.assertEqual(check(fixture).returncode, 0)
            fixture.write_text("kind,name,ip\nstatic,router\n", encoding="utf-8")
            result = check(fixture)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertIn("expected three fields", result.stderr)

    def test_invalid_pool(self):
        for start, end in (("192.0.2.150", "192.0.2.50"), ("192.0.2.50", "192.0.2.255")):
            with self.subTest(start=start, end=end):
                result = check(ROOT / "examples/cutover.csv", start, end)
                self.assertEqual(result.returncode, 2)
                self.assertIn("usable host range", result.stderr)

    def test_bad_csv_fields(self):
        cases = (
            ("kind,ip\n", "expected columns"),
            ("kind,name,ip\n", "no assignments"),
            ("kind,name,ip\nunknown,router,192.0.2.1\n", "kind must be"),
            ("kind,name,ip\nstatic,,192.0.2.1\n", "name is required"),
            ('kind,name,ip\nstatic,"truncated\n', "unexpected end of data"),
        )
        with TemporaryDirectory() as directory:
            fixture = Path(directory) / "bad.csv"
            for contents, diagnostic in cases:
                with self.subTest(diagnostic=diagnostic):
                    fixture.write_text(contents, encoding="utf-8")
                    result = check(fixture)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(diagnostic, result.stderr)

    def test_network_and_broadcast_addresses_cannot_be_used(self):
        with TemporaryDirectory() as directory:
            fixture = Path(directory) / "endpoints.csv"
            fixture.write_text(
                "kind,name,ip\nstatic,network,192.0.2.0\nreservation,broadcast,192.0.2.255\n",
                encoding="utf-8",
            )
            result = check(fixture)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(
                [row["issues"] for row in csv.DictReader(io.StringIO(result.stdout))],
                ["unusable_host_address", "unusable_host_address"],
            )
