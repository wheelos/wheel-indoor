#!/usr/bin/env bash
set -euo pipefail

workspace_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"

if ! command -v bazel >/dev/null 2>&1; then
  printf 'Bazel is not installed or not on PATH.\n' >&2
  exit 1
fi

targets=("$@")
if [[ "${#targets[@]}" -eq 0 ]]; then
  targets=("--config=dev" "//:bringup")
fi

cd "${workspace_root}"
exec bazel build "${targets[@]}"
