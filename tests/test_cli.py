import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "clusterai_cli.py"


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_version(self):
        result = self.run_cli("version")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Cluster AI CLI", result.stdout)

    def test_help(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("doctor", result.stdout)
        self.assertIn("dataset", result.stdout)
        self.assertIn("train", result.stdout)

    def test_dataset_help_and_actions(self):
        result = self.run_cli("dataset", "--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("preflight", result.stdout)

    def test_train_help(self):
        result = self.run_cli("train", "--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--max-steps", result.stdout)

    def test_missing_core_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = os.environ.copy()
            env["CLUSTERAI_CORE_DIR"] = str(Path(tmp) / "missing")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "chat"],
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("core source was not found", result.stderr.lower())


if __name__ == "__main__":
    unittest.main()
