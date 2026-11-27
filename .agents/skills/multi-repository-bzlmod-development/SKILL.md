# Multi-repository Bzlmod development

## Repository ownership

- Wheel Indoor is the Bazel product root. `wheelos.repos` pins the shared
  source snapshot imported into `pkgs/`; validate revisions together when
  updating it.
- `MODULE.bazel` selects dependency versions. `.bazelrc.dev` opts into local
  source overrides and the development registry; source overrides are not
  evidence of release readiness.
- The hardware checkout contains multiple independent Bzlmod module roots.
  Override names must match their respective `MODULE.bazel` declarations.

## Workflow

1. Import the development sources: `vcs import pkgs < wheelos.repos`.
2. Verify module names, required registry metadata and compatible versions.
3. Build from the product root: `bazel build --config=dev //:bringup`.
4. For delivery, pin immutable revisions and validate the published registry,
   lockfile and resulting runtime separately.

## Validation

- Validate the manifest with `vcs validate --input wheelos.repos`.
- Check every local override against the checkout's `MODULE.bazel`.
- Run `bash -n scripts/build.sh`, `git diff --check` and an appropriate Bazel
  build when the required environment is available.
