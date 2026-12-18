# Sharding a large Lean module

Split a module when measurement shows that one file dominates compilation or
memory. Shards work best when much of the work can compile independently. Each
module adds import and compilation overhead, so compare elapsed time, total CPU,
and peak memory on the target build. See [Build performance](build-performance.md).

## Choose module boundaries

- Keep whole Lean declarations together. For a single oversized declaration,
  extract helper lemmas or split generated data at semantic boundaries before
  moving the pieces into modules.
- Group dependent declarations and keep imports narrow and acyclic. Account for
  namespaces, section variables, private names, notation, options, instances,
  and attributes that affect elaboration in the original file.
- Keep the public statement in a small coordinator that imports the helpers it
  needs. For certificate replay, check that the aggregate consumes all batches
  and links their states in order.

## Generate a consistent module tree

Start from the canonical unsharded source or the generator's original inputs.
Generate stable module names and ordering. Measure rendered shard sizes including
imports and preambles, and use actual build timings and memory to adjust the
target size. Split any oversized proof block into smaller lemmas or batches.

Stage the full output before replacing the previous generation. If a tool
re-shards generated source, remove only the old imports that tool inserted and
check that a second run gives the same files. A per-module manifest with paths,
dependencies, byte sizes, and digests makes stale or missing output easier to
detect. See [Generated proofs](generated-proofs.md) and the sibling
[Lean sharding skill](../../lean-shard/SKILL.md).

## Check the downstream build

Build the coordinator and its real downstream target. Compare the final theorem
statement and `#print axioms` output with the original. Check that the aggregate
reaches every required helper and measure the same workloads before and after
the split.
