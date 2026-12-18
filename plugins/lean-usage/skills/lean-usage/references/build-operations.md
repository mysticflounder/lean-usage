# Build operations

Use the project's pinned Lean toolchain and its documented build entry point.
This reference describes the wrapper shipped by `lean-usage`, single-file checks,
and mathlib cache setup. See [build-performance.md](build-performance.md) for timing
and profiling.

## Security boundary

Lean, Lake, the Lean language server, and their child processes inherit the caller's
permissions. Checking can execute `#eval`, imported module initializers, custom
tactics and elaborators, Lake configuration, native code, and subprocesses. Opening
an unfamiliar project in an editor can trigger elaboration. A successful kernel
check or axiom audit addresses the proof's logical trust boundary.

Review unfamiliar source, build configuration, and dependencies before loading them
with Lean, Lake, or the language server. When isolation is needed, restrict filesystem,
credential, and network access in an independently administered environment that also
covers package managers, compilers, native executables, and their child processes.
The wrapper, its hooks, locks, and cache checks provide workflow controls only.

## `lake-build`

Use `lake-build` for project builds in sessions using this plugin, subject to the
project's build policy. Run it from the Lake root or a descendant. It searches
upward for `lakefile.toml` or `lakefile.lean` and changes to that root before running
Lake. Select a different root by changing directories or setting `LEAN_ROOT`.
Forwarding a root-changing Lake option can point the build away from the workspace
the wrapper locked and prefetched.

```bash
lake-build
lake-build Foo.Bar
```

The wrapper forwards target arguments to `lake build`. Use `lake help build` for
Lake's target syntax and options and `lake-build --help` for wrapper options. Lake
has no standard `--jobs` flag. `-K` supplies Lake configuration values, so a `jobs`
key has an effect only if the project's configuration uses it. [Lake command-line
reference](https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Lake/)

When SessionStart runs, it copies the plugin's `lake-build` to
`~/.local/share/lean-usage/bin/lake-build` and reports an absolute-path command for
that copy. The path does not change between plugin versions, so the command keeps
working after an update. Use it in these examples and append the target arguments
as usual. The optional `~/.local/bin/lake-build` symlink to the copy provides the
shorter command.
Where hooks are unavailable, use the installed plugin path with
`uv run --no-project python /path/to/plugin/bin/lake-build`. Lean and Lake must be
available through the pinned toolchain, typically through Elan on `PATH`.

Hook activation follows the host's plugin and trust settings. The `protect-lake-build`
hook blocks direct edits, patches, and recognized shell writes to both deployed paths.
SessionStart preserves an unexpected regular file there. For wrapper fixes, change
[the plugin source](../../../bin/lake-build) and update the installation.

## Environment overrides

| Variable | Effect |
|---|---|
| `LEAN_ROOT` | Overrides Lake root discovery. |
| `REAL_LAKE`, `REAL_LEAN` | Selects the executables. Normally resolved on `PATH`. |
| `MEMORY_MB` | Requests Lean's `-M` setting through a temporary `lean` shim on `PATH`. Defaults to `16384`. Lake can call Lean by absolute path, bypassing the shim. |
| `LOCKFILE` | Overrides the PID-lock path, normally `<lake-root>/.lake/lake-build.lock`. Relative paths are resolved from the caller's working directory. |
| `LEAN_USAGE_STATE_DIR` | Sets the telemetry directory, normally `~/.local/state/lean-usage`. |
| `LAKE_BUILD_TARGET_S`, `LAKE_BUILD_CEIL_S` | Set successful-build warning thresholds. Defaults are `600` and `1800` seconds. |
| `LAKE_BUILD_NO_MODULE_STATS` | A nonempty value disables per-target timing records. |
| `LEAN_USAGE_SKIP_CACHE_CHECK=1` | Disables the raw-build cache guard when set in the hook's environment. The wrapper still performs its own prefetch. |

## Limits and concurrency

The wrapper uses a stale-PID-aware lock to coordinate top-level wrapper calls
sharing the same lock path. It exits if the owner PID is live. The first line
of the lock contains the PID. The second line contains optional JSON fields
`sid`, `tmux_pane`, and `build_log`, reported on lock contention when available.
PID-only lock files also work. Session IDs and panes come from the caller's
environment.

The wrapper prints the absolute path to its live log at startup. Check this path
for cache prefetch output and merged Lake output. Logs are retained in
`lake-build-logs/` beside the lock after the build ends. On normal exit and handled
interrupts, the wrapper attempts to remove its lock and temporary shim.

Raw Lean processes and builds with different lock paths can run independently.
Coordinate with the owner of a running build before starting overlapping work in
the same tree. Make related source edits before building and rebuild affected
targets after edits. Check active builds and available memory before starting
resource-heavy work across projects. Use CI or OS resource controls when a hard
aggregate limit is required.

## Direct `lake env lean` exceptions

Use direct Lean for an authorized single-file check, minimal reproducer, or
profiler run. From the Lake root, with imports already built:

```bash
lake env lean path/to/Module.lean
lake env lean -Dprofiler=true path/to/Module.lean
```

On Lean 4.36, `lake lean` can build dependencies. Use `lake env lean` for
the deliberate file check above when imports are already built.

Use the project build entry point for build artifacts consumed by other modules.
If the project needs a specialized helper to emit `.olean` and `.ilean` files, use
Lake's output paths for the pinned toolchain and coordinate concurrent writers with
the project's existing locking protocol. Check the pinned compiler's `lean --help`
when supplying resource flags such as `-M`. Keep the resource settings comparable
when measuring a change.

## Mathlib cache

`lake-build` runs `lake exe cache get` before `lake build` when it detects a
mathlib dependency. A nonzero prefetch exit stops the wrapper before the build
phase. Check the log for download coverage and unpacking diagnostics, especially
for fork or development revisions. For direct checks or CI without the wrapper,
run `lake exe cache get` from the Lake root after resolving dependencies.

The cache client downloads shared archives and unpacks matching build artifacts
into the workspace. These include mathlib and supported dependency artifacts.
The project's own modules typically build separately. Use a trusted cache source
appropriate to the pinned revisions. [Mathlib cache README](https://github.com/leanprover-community/mathlib4/blob/master/Cache/README.md)

Use the **mathlib** version to select the endpoint setup.

| Mathlib version | Cache setup |
|---|---|
| `v4.34.0` or later | Uses the new endpoint by default. |
| `v4.27.0` through `v4.34.0-rc2` | Set `MATHLIB_CACHE_GET_URL=https://cache.mathlib.org/mathlib4` in the shell, CI job, or container that runs `lake-build` or `lake exe cache get`. |
| Older than `v4.27.0` | Upgrade the mathlib pin where feasible. These clients lack the endpoint override. |

Keep the `lake exe cache get` entry point for supported mathlib releases. The
native Lake cache migration is experimental as of the 2026-12-09 announcement.
For CI using `lean-action`, use `v1.7.0` or later for the endpoint transition.
For repeated CI on the same revision, reuse archives through an image or a shared
`MATHLIB_CACHE_DIR` with serialized writes. [Mathlib cache migration announcement](https://leanprover-community.github.io/blog/posts/modernizing-the-mathlib-cache-infrastructure/)

The plugin's raw-build guard uses `.olean` counts and timestamps as a heuristic
for an empty or stale cache. It allows the wrapper's prefetch to run. For an
authorized source build of mathlib, use the project's documented source-build
procedure. If the raw-build hook is active, set `LEAN_USAGE_SKIP_CACHE_CHECK=1`
in its environment and invoke `lake build` directly. Track dependency compilation
separately when comparing project build times.

See [vendoring.md](vendoring.md) for pinning and upgrades, and
[generated-proofs.md](generated-proofs.md) for project-owned artifacts.
