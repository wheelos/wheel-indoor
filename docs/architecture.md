# Indoor product architecture

## Boundary and current status

Wheel Indoor is a product integration root, independent of Apollo-Lite and
other peer products. Shared repositories own drivers, algorithms, middleware
and message types. Wheel Indoor owns the selected versions, module
composition, product-level launch topology, integration contracts and
acceptance. A deployment owner selects and reviews the actual vehicle,
sensors, calibration, map, model assets and site safety limits.

The current root `//:bringup` runtime contains LiDAR, vehicle and Transform.
It is a hardware bringup artifact, **not an autonomous or vehicle-qualified
product**. It intentionally has no default DAG or launch. The module
contributions can contain example DAGs and configurations; their inclusion
does not make them reviewed for a deployment. An explicitly supplied DAG or
launch can start hardware, so this is not an actuator safety mechanism.

No nested `products/wheel_indoor` package or generic plugin framework is
needed for one product. Add a separate product target or profile only when
there is a real, independently validated composition to select.

## Core product and runtime model

The [pinned Core runtime rules](https://github.com/wheelos/core/blob/854e2b31ce13aa20f62898d670da979d8f4a8b0f/runtime/README.md)
define the integration boundary:

1. A shared capability exports a `runtime_module`/`RuntimeModuleInfo` with its
   component libraries, runtime resources and declared dependencies. Indoor
   selects those exported module labels; it does not install a separate Core
   for each capability.
2. The indoor root uses Core's `runtime_product` to combine the selected
   modules and product-owned files into **one** runtime. Core supplies the
   shared Cyber configuration and tool set. The same definition produces
   `//:bringup`, `//:bringup_run`, `//:bringup_files`,
   `//:bringup_package` and `//:bringup_install`.
3. Runtime composition decides what is packaged, not what starts or how many
   processes run. A reviewed launch selects DAGs/processes; DAGs load
   registered Cyber components and specify readers and configurations.
   Channels and message types connect components. Repository or module
   boundaries do not dictate process boundaries.
4. Module names and runtime destinations must not conflict. Product `files`
   can explicitly replace module defaults under `conf/`, `dag/` and
   `launch/`; other conflicting entries are rejected. Components and DAGs
   should reference runtime-relative paths, not `pkgs/` or Bazel output paths.

Today this model is implemented only for the three bringup contributions.
Their inclusion does not select a working LiDAR backend or vehicle profile,
create an indoor launch graph, or prove that their channels and frames form a
closed loop. The smoke test checks the runtime's module libraries and that
`bin/run` without a DAG or launch fails; it does not start components or test
communication, hardware, shutdown, safety or release compatibility.

The `wheelos_core` module version in `MODULE.bazel` is not proof that the
published release contains the runtime API used here: development overrides
select the exact Core checkout pinned in `wheelos.repos`. Release consumption
must separately verify the published API and dependency graph.

## Target closed loop

```text
LiDAR + IMU if required + vehicle feedback -> localization -> pose / TF
LiDAR + pose / TF -> obstacle or occupancy representation
route or explicit path + pose + obstacles + feedback -> planning -> trajectory
trajectory + pose + vehicle feedback -> control -> vehicle -> feedback
```

Safety supervision and a vehicle-level emergency stop are separate from this
nominal path. The deployment must define who can command a stop, its priority,
its actuator path and how communication loss is handled. Software supervision
is not a substitute for an independently engineered emergency stop.

The initial scope should be one vehicle, a bounded indoor site and low speed.
A reviewed fixed route may replace routing initially, but it must have an
explicit interface to planning. A local occupancy/cost map can be the first
obstacle representation if the planner consumes it; object detection and
tracking are complementary when dynamic-object semantics are needed.

## Integration contracts

These are requirements for future module integration, not claims that the
current runtime implements them:

| Boundary | Required contract |
| --- | --- |
| Sensor and vehicle input | Message type and channel, frame, units, clock and timestamp meaning, rate, freshness, sequence/reset behavior and health. LiDAR point timing and IMU calibration are required when the selected localization needs them. |
| Localization and TF | Pose reference point and axes, frame identities, timestamps, quality/status and reset semantics. Define a single publisher for each TF edge and pose channel. If continuous odometry is available, a future `map -> odom -> base_link` tree must have one owner per edge; an absolute-only implementation must not publish a competing edge. |
| Obstacle representation | Frame, timestamp, observed coverage, resolution, lifetime and unknown-space semantics. Unknown, stale or unobserved space must not silently become free space. Bind the vehicle footprint and inflation policy to the selected planner. |
| Route, planning and control | Route/path frame and validity; trajectory frame, time basis, vehicle reference point, validity horizon and stop behavior; vehicle feedback, command units, limits and ownership. Do not equate an accepted planning input with an executable trajectory. |
| Safety | Explicit mode/authority arbitration, watchdog timeouts, fault transitions and tested stop behavior for stale inputs, invalid localization, missing trajectories and lost vehicle communication. The vehicle-specific safe state must be validated, not inferred from a generic software message. |

Thresholds, message mappings and frames must be selected and tested for the
actual vehicle and site. Coordinate and timestamp conversions belong at
explicit adapters, not in unrelated modules. Where module interfaces do not
match, implement and test the adapter in the appropriate capability repository
before adding it to the product.

### Core channel semantics relevant to indoor operation

The pinned [Core channel contract](https://github.com/wheelos/core/blob/854e2b31ce13aa20f62898d670da979d8f4a8b0f/docs/guides/runtime-contract-v1.md)
describes current behavior, not a blanket real-time or delivery guarantee:

- A successful `Writer::Write()` means synchronous transport submission, not
  receipt or processing. In HYBRID mode it can succeed with no active reader
  or when only one of several backends accepts. A control command therefore
  needs independent vehicle feedback and an application-level timeout; the
  write result is not actuator acknowledgement.
- A reader's default pending queue is one; initial fetch and overflow can skip
  to the newest available message. Specify and test queue, QoS and
  out-of-order/gap behavior for each sensor and control boundary. Increasing
  queue depth alone does not establish delivery or bounded latency.
- Message timestamps are application-defined. Core reader delay measures time
  since local enqueue, not source time or end-to-end latency. Define clock
  domains, synchronization, sensor measurement times and freshness checks.
- Core does not guarantee a callback deadline, total order across writers or
  backends, or crash recovery after forced termination. Test startup,
  disconnect, stale inputs, restart and safe-stop behavior with the selected
  transport and processes; do not infer them from an in-process smoke test.

## Capability selection

| Capability | Initial decision |
| --- | --- |
| LiDAR and vehicle | Reuse `hardware.lidar` and `hardware.vehicle` with the selected backend and CAN configuration. IMU is required only by the chosen localization; reuse a sensor-provided stream if its contract is sufficient, otherwise add a shared IMU driver. |
| Localization | Evaluate shared localization/OpenLoc and NDT with actual indoor data. The current OpenLoc Cyber host expects its documented global inputs and does not provide a qualified indoor relative-odometry-to-planning chain; it must not be presented as one. |
| Perception | Start with the obstacle/occupancy output required by the selected planner; validate coverage and dynamic obstacles. The existing LiDAR detector alone is not tracking or a complete occupancy pipeline. |
| Routing, planning, control | Evaluate shared capability repositories against indoor map, vehicle and trajectory contracts. The existing local-planning foundation is not by itself a production Cyber/control integration. Add only validated components, not placeholders. |
| Safety | Select and verify shared monitoring/guardian capabilities where applicable; complete vehicle-specific stop and emergency-stop integration separately. |

## Build, deployment and acceptance

- `wheelos.repos` pins the development source snapshot. `MODULE.bazel` owns
  Bzlmod dependencies; `.bazelrc.dev` selects local source overrides. A source
  pin does not lock third-party resolution or qualify a release.
- Core's `runtime_product` produces the runtime tree, launcher, package and
  installer from the same composition. At runtime `WHEELOS_CONFIG_ROOT` is an
  optional whole-file overlay; an absent override can fall back to a shipped
  default. `WHEELOS_ASSET_ROOT` selects an asset root and defaults to the
  runtime's `assets/`. Neither setting makes an example configuration safe.
- Config overlay resolution is not an automatic rewrite of paths embedded in
  protobufs or flag files. Component owners must resolve nested configuration
  paths explicitly, for example with `ComponentBase::GetProtoConfigFromPath`;
  generic `GetProtoFromFile` reads the supplied path directly. Verify every
  chosen component's loader and asset contract when integrating it.
- The current product declares **no** `required_configs` or `required_assets`.
  Once actual deployment keys are known, use Core's gates: required configs
  must exist under an explicit `WHEELOS_CONFIG_ROOT`; required assets must
  exist under the selected asset root and match declared SHA-256 digests.
  The generated launcher and `bin/commands/mainboard` / `cyber_launch`
  wrappers apply these checks. Direct invocation of the underlying binaries
  bypasses the wrapper checks. These gates do not replace semantic review,
  operational supervision or hardware safety.
- Release acceptance requires immutable published module versions, a
  validated registry and lockfile, matching vehicle/site assets, and an
  independently verified installed or extracted runtime. Current development
  overrides do not meet that bar.
- Integrate incrementally: record/replay sensor and localization data; validate
  obstacle representation and trajectory contracts; then simulation or HIL
  with delayed, lost and inconsistent inputs and verified stopping. Only
  after a reviewed site/vehicle safety assessment and explicit approval should
  a restricted real-vehicle evaluation occur.
