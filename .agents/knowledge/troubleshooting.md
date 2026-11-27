# Troubleshooting

## Rules / Facts

- Use the Bazel version in `.bazelversion`, preferably via Bazelisk.
- For local source builds, run `vcs import pkgs < wheelos.repos`, then pass
  `--config=dev`. Each override in `.bazelrc.dev` must match its checkout's
  declared Bzlmod module name.
- If dependency resolution fails, inspect the configured registries and local
  development registry. Source overrides do not constitute a release.
- vcstool 0.3.0 can fail to validate a manifest with commit pins due to an
  `UnboundLocalError`. Check the pinned commits against their remotes and
  imported checkout revisions instead; this does not change import behavior.
- Build from the repository root. Deployment configuration, sensors and
  vehicle safety must be reviewed independently of a successful build.

## Sources

- `README.md`
- `MODULE.bazel`
- `.bazelrc.dev`
- `wheelos.repos`
