# Wheel Indoor

Wheel Indoor is the product integration root for indoor autonomy. It is a peer
of Apollo-Lite, not a dependency or a copy of it. Shared middleware, hardware
and algorithms remain in their own repositories; this product selects their
runtime modules, topology, configuration and deployment assets.

## Current product

The root `//:bringup` target uses Core's `runtime_product` to assemble LiDAR,
vehicle and Transform modules. Related targets are `//:bringup_run`,
`//:bringup_package` and `//:bringup_install`.

This is a **bringup skeleton, not an autonomous closed loop**. It has no
default launch graph, selected sensors or vehicle, indoor localization,
obstacle representation, routing, planning, control or safety supervision.
No component is started by building or installing it. A physical deployment
requires reviewed vehicle parameters, calibration, map, runtime configuration
and a separately validated safety plan.

## Development

The repository root is the Bazel workspace. Install vcstool and Bazelisk,
which selects the version in `.bazelversion`, then import the shared source
repositories and development registry:

```bash
vcs import pkgs < wheelos.repos
bazel build --config=dev //:bringup
bazel test --config=dev //:bringup_smoke_test
```

`wheelos.repos` selects source checkouts in the ignored `pkgs/` directory;
`MODULE.bazel` declares product dependencies; `.bazelrc.dev` maps module names
to those checkouts. The source revisions are pinned to the current integration
baseline; change and validate them together when upgrading. Existing checkouts
must match the manifest, and local changes are not covered by the pins.
`./scripts/build.sh` is a thin Bazel wrapper that builds
`//:bringup` with `--config=dev` when called without arguments and passes
explicit arguments through unchanged.

The default hardware settings do not select a LiDAR backend or vehicle. Set
the relevant `@hardware.build//tools/hardware` flags for the actual deployment
and supply reviewed sensor, CAN, vehicle and calibration configuration before
creating a launch graph. Module-provided example DAGs and configurations are
not approved defaults: explicitly starting one may activate hardware.

Some runtime modules are not yet published with the required interface;
development source overrides are therefore currently required. A release must
use immutable source versions and a verified registry/lockfile, and must
validate packaging separately; a successful source build is not release or
vehicle acceptance.

## Product design

The root `BUILD.bazel` declares the product, while `MODULE.bazel` and
`wheelos.repos` manage its dependencies. Add indoor topology and product
defaults here only when their interfaces are ready. Keep site maps, vehicle
parameters, sensor calibration and model artifacts as reviewed deployment
inputs; do not copy shared drivers or algorithms into the product.

Next capabilities are indoor localization and its required sensor inputs,
local obstacle/occupancy representation, route or explicit path, planning,
control, vehicle feedback and an independent safety mechanism. Validate
recorded data and simulation or hardware-in-the-loop, including stale data,
localization loss, communication failures and safe stopping, before any
approved low-speed vehicle operation.

The [architecture](docs/architecture.md) defines how the product follows
Core's runtime composition, channel and configuration contracts, alongside
indoor closed-loop interfaces and safety boundaries. It separates requirements
for future integrations from what the current product provides.
