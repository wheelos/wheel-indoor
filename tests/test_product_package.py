import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("bazel"), "Bazel is not installed")
class ProductPackageTest(unittest.TestCase):
    def test_product_and_module_labels_are_discoverable(self):
        version = subprocess.run(
            ["bazel", "--version"],
            cwd=tempfile.gettempdir(),
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        major = re.search(r"\b(\d+)\.", version)
        if major and int(major.group(1)) >= 9:
            self.skipTest("Bazel 9 no longer supports WORKSPACE fixtures")
        workspace_flags = (
            ["--enable_workspace"] if major and int(major.group(1)) >= 8 else []
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "indoor"
            workspace.mkdir()
            shutil.copy2(ROOT / "BUILD.bazel", workspace / "BUILD.bazel")
            modules = {
                "core": "core",
                "hardware.lidar": "lidar",
                "hardware.vehicle": "vehicle",
                "wheelos_transform": "transform",
            }
            declarations = ['workspace(name = "test_indoor")']
            for name, directory in modules.items():
                module = root / directory
                module.mkdir()
                declarations.append(
                    f'local_repository(name = "{name}", path = "{module}")'
                )
                (module / "WORKSPACE").write_text("")
            (workspace / "WORKSPACE").write_text("\n".join(declarations) + "\n")
            runtime = root / "core/runtime"
            runtime.mkdir()
            (runtime / "BUILD").write_text("")
            (runtime / "product.bzl").write_text(
                "def runtime_product(name, modules = [], package_file_name = None, **kwargs):\n"
                "    native.filegroup(name = name, srcs = modules)\n"
            )
            (root / "lidar/BUILD").write_text('filegroup(name = "lidar")\n')
            (root / "vehicle/BUILD").write_text('filegroup(name = "vehicle")\n')
            transform = root / "transform/modules/transform"
            transform.mkdir(parents=True)
            (transform / "BUILD").write_text('filegroup(name = "transform")\n')

            result = subprocess.run(
                [
                    "bazel",
                    "--batch",
                    f"--output_user_root={root / 'bazel-output'}",
                    "query",
                    "--enable_bzlmod=false",
                    *workspace_flags,
                    "deps(//:bringup, 1)",
                ],
                cwd=workspace,
                env=os.environ.copy(),
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            for label in (
                "//:bringup",
                "hardware.lidar",
                "hardware.vehicle",
                "wheelos_transform",
            ):
                self.assertIn(label, result.stdout)


if __name__ == "__main__":
    unittest.main()
