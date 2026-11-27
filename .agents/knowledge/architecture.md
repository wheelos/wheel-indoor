# Architecture

## Rules / Facts

- Wheel Indoor is an independent product integration root and Bazel workspace;
  Apollo-Lite is a peer, not a dependency.
- Root `BUILD.bazel` declares `//:bringup` through Core's `runtime_product`.
  It composes LiDAR, vehicle and Transform, without a default launch or a
  complete autonomy loop.
- `MODULE.bazel` owns product dependency versions; `.bazelversion` selects the
  Bazel version. `wheelos.repos` pins development source checkouts in `pkgs/`;
  `.bazelrc.dev` maps the corresponding Bzlmod module names to them.
- Hardware is one checkout containing separate `hardware.build`,
  `hardware.canbus`, `hardware.lidar` and `hardware.vehicle` module roots.
- `scripts/build.sh` runs Bazel from this root. Site-specific maps, vehicle
  parameters, calibration and assets are external reviewed deployment inputs.
- `docs/architecture.md` distinguishes the present bringup artifact from
  future closed-loop integration requirements and safety acceptance.

## Sources

- `README.md`
- `BUILD.bazel`
- `MODULE.bazel`
- `wheelos.repos`
- `.bazelrc.dev`
- `docs/architecture.md`
