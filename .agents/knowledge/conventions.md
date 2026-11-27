# Conventions

## Rules / Facts

- Keep the product definition at the repository root until there are genuinely
  distinct products; do not duplicate the repository name in a nested path.
- Compose reusable runtime modules rather than copying capability
  implementations. Add product topology and defaults only for validated
  interfaces; keep site-specific inputs outside the product.
- Keep source URLs and revisions in `wheelos.repos`, dependency versions in
  `MODULE.bazel`, and optional local overrides in `.bazelrc.dev`.
- Use `pkgs/` only for vcstool-managed source checkouts. Keep it untracked.
- Keep `scripts/build.sh` a thin wrapper around Bazel and pass user arguments
  through unchanged.

## Sources

- `README.md`
- `.gitignore`
- `wheelos.repos`
- `scripts/build.sh`
