"""Verify field-recording-manifest-index through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('both formats',
          [{'title': 'Reed beds', 'location': 'North Pond', 'file': 'reeds.wav'},
           {'type': 'recording/v2',
            'recording': {'title': 'Reed beds', 'place': 'North Pond', 'media': 'reeds.wav'}}],
          {'records': [{'title': 'Reed beds', 'place': 'North Pond', 'media': 'reeds.wav'},
                       {'title': 'Reed beds', 'place': 'North Pond', 'media': 'reeds.wav'}],
           'diagnostics': []},
          None),
         ('unsupported',
          [{'type': None},
           {'type': 'recording/v2',
            'recording': {'title': 'Reed beds', 'place': 'North Pond', 'media': 'reeds.wav'}}],
          {'records': [{'title': 'Reed beds', 'place': 'North Pond', 'media': 'reeds.wav'}],
           'diagnostics': [{'record': 1, 'error': 'unknown type: None'}]},
          None)]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["field-recording-manifest-index", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)
