# Dependency pinning and vendoring

For reproducible builds, keep `lean-toolchain`, the Lake configuration, and the
Lake-generated `lake-manifest.json` together in version control. The manifest
records resolved Git revisions. Update the dependency declarations and use
`lake update` to regenerate the resolutions, then review the manifest diff for
transitive changes. Check `lake help update` for selective updates and toolchain
handling in your version of Lake. [Lake reference](https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Lake/)

## Revisions

Use a full commit SHA for an immutable Git revision or a reviewed release tag
with a committed manifest recording its resolved SHA. A branch permits future
updates to resolve to a different commit. Cache coverage depends on which matching
artifacts were published, so check the result for the resolved revision. A release
is often a good starting point for broad coverage.

For a new mathlib project, choose a recent stable release compatible with the other
dependencies. Use the exact toolchain declared in that mathlib revision's
`lean-toolchain` and pin both together. Check the official release pages when
choosing the pair. [Mathlib releases](https://github.com/leanprover-community/mathlib4/releases),
[Lean releases](https://github.com/leanprover/lean4/releases)

This TOML template uses Reservoir. Replace the placeholder with the selected mathlib
tag or commit.

```toml
[[require]]
name = "mathlib"
scope = "leanprover-community"
rev = "<mathlib-tag-or-commit>"
```

## Match `lean-toolchain`

Check the exact mathlib revision's `lean-toolchain` and run `lean --version` from
your Lake root to confirm the active compiler. Mismatched toolchains can make
compiled artifacts unusable or trigger source rebuilds. If an existing project
pins an older compatible pair, use the [cache migration table](build-operations.md#mathlib-cache)
to see what its cache client needs.

## Upgrading Lean and mathlib

1. Start from a working baseline. Select compatible Lean and mathlib revisions
   and review the changes for other direct dependencies.
2. Update the pins together. Refresh and review the manifest, including Lake's
   changes to `lean-toolchain`, and verify cache coverage for the resolved versions.
3. Build the project's normal targets using its build policy. Resolve deprecation
   warnings where possible. If a large jump has substantial breakage, use compatible
   intermediate releases to recover replacement-name diagnostics, or inspect the
   earlier aliases and upstream history. [Mathlib deprecation policy](https://leanprover-community.github.io/contribute/style.html#deprecation)
4. Rerun applicable project checks and retain the previous dependency and toolchain
   pins for rollback. Compare build performance with comparable cache states.

If cache retrieval fails, diagnose the [endpoint and artifact coverage](build-operations.md#mathlib-cache)
first. Use an authorized source build when the selected revision requires one.
Track its dependency build cost separately. Recheck assumptions about project-owned
compiled artifacts after toolchain changes. For pinned evidence environments, see
[generated proofs](generated-proofs.md) and [frozen certificate banks](freezing-certificate-banks.md).

## Local path dependencies

Use a path relative to the requiring package for sibling development, a monorepo,
or vendored source. The checkout and CI must provide the same relative layout.
For vendoring, record the upstream revision, license, and any local patches so
updates are reproducible.

```toml
[[require]]
name = "foo"
path = "vendor/foo"
```

## Third-party Git dependencies

An explicit Git dependency specifies its source URL directly. Review its source
and build configuration before updating it. See the [security boundary](build-operations.md#security-boundary).

```toml
[[require]]
name = "foo"
git = "https://github.com/owner/repo"
rev = "<full-commit-sha-or-reviewed-tag>"
```

## Mirrors and air-gapped hosts

Lake uses Git for Git dependencies. Set a Git `url.<mirror>.insteadOf` rewrite
in the environment that needs the mirror to preserve the logical upstream URL
in the Lake configuration. A Git mirror supplies source. Provision the pinned
Lean toolchain and any needed compiled artifacts separately for offline builds.
See the [mathlib cache instructions](build-operations.md#mathlib-cache) for endpoint
settings and archive reuse.
