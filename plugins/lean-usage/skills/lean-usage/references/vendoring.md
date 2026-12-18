# Dependency pinning and upgrades

- Keep `lean-toolchain`, the Lake configuration and `lake-manifest.json` together
  in version control. After `lake update`, review the manifest diff for
  transitive changes.
- Take the toolchain from the chosen mathlib revision's own `lean-toolchain` and
  pin the two together.
- For a large Lean and mathlib jump, step through compatible intermediate
  releases so the deprecation aliases still name the replacements.
- Review a third-party dependency's source and build configuration before
  updating it. See the [security boundary](build-operations.md#security-boundary).
- For an existing project on an older mathlib pin, check the
  [cache migration table](build-operations.md#mathlib-cache) for what its cache
  client needs.
