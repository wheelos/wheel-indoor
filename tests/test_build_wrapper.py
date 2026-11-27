import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class BuildWrapperTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "scripts").mkdir()
        shutil.copy2(ROOT / "scripts/build.sh", self.root / "scripts/build.sh")
        self.bin = self.root / "bin"
        self.bin.mkdir()
        bazel = self.bin / "bazel"
        bazel.write_text('#!/bin/bash\nprintf "%s\\n" "$PWD" "$@" > "$TRACE"\n')
        bazel.chmod(0o755)
        self.trace = self.root / "trace"
        self.env = os.environ.copy()
        self.env["PATH"] = str(self.bin) + os.pathsep + self.env["PATH"]
        self.env["TRACE"] = str(self.trace)

    def run_wrapper(self, *args):
        return subprocess.run(
            [str(self.root / "scripts/build.sh"), *args],
            env=self.env,
            text=True,
            capture_output=True,
        )

    def test_default_selects_indoor_product_from_own_workspace(self):
        result = self.run_wrapper()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.trace.read_text().splitlines(),
            [
                str(self.root),
                "build",
                "--config=dev",
                "//:bringup",
            ],
        )

    def test_user_arguments_are_passed_through(self):
        args = ("--config=dev", "@core//cyber/...")
        result = self.run_wrapper(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.trace.read_text().splitlines()[2:], list(args))

    def test_bazel_failure_is_propagated(self):
        bazel = self.bin / "bazel"
        bazel.write_text("#!/bin/bash\nexit 42\n")
        result = self.run_wrapper("--config=dev", "//:bringup")
        self.assertEqual(result.returncode, 42)


if __name__ == "__main__":
    unittest.main()
