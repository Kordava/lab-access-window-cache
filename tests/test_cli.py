"""Verify lab-access-window-cache through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('close then next day',
          {'windows': [['09:00', '12:00'], ['14:00', '18:00']],
           'queries': ['2026-03-01T17:59:00Z',
                       '2026-03-01T17:59:30Z',
                       '2026-03-01T18:00:00Z',
                       '2026-03-02T09:00:00Z']},
          [{'allowed': True, 'expires': '2026-03-01T18:00:00Z', 'cache': 'refresh'},
           {'allowed': True, 'expires': '2026-03-01T18:00:00Z', 'cache': 'hit'},
           {'allowed': False, 'expires': '2026-03-02T09:00:00Z', 'cache': 'refresh'},
           {'allowed': True, 'expires': '2026-03-02T12:00:00Z', 'cache': 'refresh'}],
          None),
         ('outside before opening',
          {'windows': [['09:00', '12:00'], ['14:00', '18:00']], 'queries': ['2026-03-01T08:30:00Z']},
          [{'allowed': False, 'expires': '2026-03-01T09:00:00Z', 'cache': 'refresh'}],
          None)]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["lab-access-window-cache", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)
