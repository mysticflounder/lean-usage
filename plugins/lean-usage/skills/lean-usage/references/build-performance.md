# Build performance

Measure a representative target with the pinned toolchain and the intended cache
state. Record host load and dependency setup separately when comparing build times.
See [build-operations.md](build-operations.md) for wrapper and cache behavior.

## Budget

Use the project's own turnaround and resource goals where available. The wrapper
warns on successful builds over its default thresholds of 600 and 1800 seconds.
`LAKE_BUILD_TARGET_S` and `LAKE_BUILD_CEIL_S` change those warnings. Use a timing
regression or a consistently slow target to choose what to investigate.

Before raising an elaboration limit, profile the slow file with
`lake env lean -Dprofiler=true`, a
[direct-check exception](build-operations.md#direct-lake-env-lean-exceptions) to
the wrapper. Prefer a measured `set_option … in` override scoped to the
declaration that needs it.

## Timing records

The wrapper appends best-effort JSONL telemetry under
`${LEAN_USAGE_STATE_DIR:-$HOME/.local/state/lean-usage}`. Use the build log to
investigate prefetch failures or invocations that never reached the Lake build
phase and therefore have no timing row.

`build-stats.jsonl` records the Lake root, arguments, time, exit code, a `build_id`,
and the build-log path. Interpret these fields when comparing runs.

| Field | Meaning |
|---|---|
| `duration_s` | Elapsed whole seconds for the Lake build phase. Cache prefetch, wrapper setup, and teardown are outside this interval. |
| `exit_code`, `interrupted` | A handled signal during Lake's build phase produces a partial row with exit code `128 + signal`. Use successful, completed builds for ordinary comparisons. |
| `recompiled` | Counts observed `Built`, `Building`, or `Compiling` activity lines. A single target can contribute multiple lines. Zero means the wrapper matched no activity lines. Check the log and Lake output settings to establish whether the build was a cache hit. |
| `memory_mb` | Requested `MEMORY_MB` setting. See the [wrapper limits](build-operations.md#environment-overrides) for how this reaches Lean. |

Older records can omit newer fields. Appends across projects have no shared lock.
Validate the JSONL if using it as measurement input.

### Per-module build times

`module-build-stats.jsonl` records matching Lake `Built … (duration)` progress
lines. The `module` field stores Lake's target label, which can include a facet.
`duration_s` is Lake's reported time for that line and can be `null` for an
unrecognized duration. `warnings` comes from Lake's warning marker. Records are
written as lines arrive, so an interrupted build can have some completed target
rows. Coverage depends on the toolchain and progress output. Disable these rows
with `LAKE_BUILD_NO_MODULE_STATS=1`.

Take `build_id` from the relevant build record to list its slowest reported targets.

```bash
stats_dir=${LEAN_USAGE_STATE_DIR:-$HOME/.local/state/lean-usage}
build_id='paste-build-id-here'
jq -s --arg id "$build_id" '
  map(select(.build_id == $id and (.duration_s | type) == "number"))
  | sort_by(-.duration_s) | .[:10]
' "$stats_dir/module-build-stats.jsonl"
```

Parallel targets can overlap, so compare target timings and whole-build elapsed
seconds separately.

## Shard deliberately

Consider isolating a target that dominates incremental rebuilds. Independent
modules can build in parallel, while each new module can add import and setup
cost. Keep related lemmas or generated batches together and use a small
composition module where that makes the dependency graph easier to build and
maintain. If generated certificate cost comes from elaborating an inline payload,
inspect payload ingestion before splitting replay steps. See
[generated proofs](generated-proofs.md#bank-large-sat-certificates) and
[sharding](sharding.md) for implementation options.

