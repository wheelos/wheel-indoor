#!/usr/bin/env bash
set -euo pipefail

runtime="${TEST_SRCDIR}/${TEST_WORKSPACE}/$1"

python3 - "${runtime}" <<'PY'
import json
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1])
manifest = json.loads((root / "conf/runtime.json").read_text())
assert set(manifest["modules"]) == {"lidar", "vehicle", "transform"}
for component in (
    "lidar/liblidar_driver_component.so",
    "vehicle/libcanbus_component.so",
    "transform/libstatic_transform_component.so",
):
    assert (root / "lib/components" / component).is_file(), component

result = subprocess.run(
    [str(root / "bin/run")], capture_output=True, text=True, timeout=10
)
assert result.returncode == 2, result
assert "select exactly one --dag or --launch" in result.stderr, result.stderr
PY
