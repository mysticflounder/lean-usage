# Build performance

Measure a representative target with the pinned toolchain and the intended cache
state. Record host load and dependency setup separately when comparing build times.
See [build-operations.md](build-operations.md) for wrapper and cache behavior.

## Budget

Use the project's own turnaround and resource goals where available. The wrapper
warns on successful builds over its default thresholds of 600 and 1800 seconds.
`LAKE_BUILD_TARGET_S` and `LAKE_BUILD_CEIL_S` change those warnings. Use a timing
regression or a consistently slow target to choose what to investigate.

## Heartbeat policy

Lean reports which resource limit was exhausted. `maxHeartbeats` controls the
overall elaboration budget, including tactics. `synthInstance.maxHeartbeats`
controls the budget per typeclass synthesis problem. `maxRecDepth` separately
bounds recursion depth. Scope overrides with `set_option … in`. Check the
pinned version's option descriptions before changing or disabling limits. [Lean option
syntax](https://lean-lang.org/doc/api/Lean/Parser/Command.html), [instance synthesis
options](https://lean-lang.org/doc/reference/latest/Type-Classes/Instance-Synthesis/#instance-synth-parameters)

Reproduce the problem on the pinned toolchain. Use profiling or a focused trace to
find the expensive operation, then simplify terms or tactics, reduce instance
search, or split generated work as appropriate. If a higher limit remains useful
and the project allows it, prefer a measured finite override on the affected
declaration. Use the same resource settings when comparing revisions. If a project
intentionally disables a limit for a generated workload, document how it bounds
the workload and check its normal consumer targets after the change.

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

## Profile before optimizing

Run a [direct single-file check](build-operations.md#direct-lake-env-lean-exceptions)
from the Lake root with built imports and the project's compiler arguments. Add
`-Dprofiler=true` to inspect Lean's timing breakdown. In source, use
`set_option profiler true in` to focus on one command. Use the available platform
resource monitor for elapsed time, CPU time, and peak memory.

```bash
# macOS
/usr/bin/time -l lake env lean -Dprofiler=true path/to/File.lean
# Linux with GNU time installed
/usr/bin/time -v lake env lean -Dprofiler=true path/to/File.lean
```

| Expensive operation | Change to try |
|---|---|
| Imports | Inspect transitive imports and narrow broad imports where practical. |
| Elaboration or metavariable work | Add type information, simplify terms, or factor a declaration. |
| Tactics or simplification | Restrict the search or simp set, or use a direct lemma. |
| Instance synthesis | Confirm with a focused `trace.Meta.synthInstance` run, then simplify the instance problem or reuse synthesized instances. |
| Linting or repeated warnings | Inspect the warnings and fix their source, including the emitter for generated code. |

Profile to localize cost, then benchmark with the original compiler settings to
measure the change.

## Shard deliberately

Consider isolating a target that dominates incremental rebuilds. Independent
modules can build in parallel, while each new module can add import and setup
cost. Keep related lemmas or generated batches together and use a small
composition module where that makes the dependency graph easier to build and
maintain. If generated certificate cost comes from elaborating an inline payload,
inspect payload ingestion before splitting replay steps. See
[generated proofs](generated-proofs.md#bank-large-sat-certificates) and
[sharding](sharding.md) for implementation options.

## A/B method

1. Choose the same representative targets and record the source revision,
   toolchain, cache state, resource settings, and whether the run is incremental.
2. Change one factor and repeat under comparable host load. Keep generated input
   fixed when measuring a compiler or build change.
3. Compare elapsed time, CPU time, memory, or profiler buckets as appropriate.
   Rebuild the consumer and rerun the project's applicable proof checks.
