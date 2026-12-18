# Lean 4 and Lake usage

Follow the target repository's build and verification instructions. When using
the plugin's `lake-build` wrapper, append the target to the command supplied by
SessionStart. The wrapper performs its own mathlib cache prefetch. See
[build operations](../skills/lean-usage/references/build-operations.md) for
installation paths, single-file checks and troubleshooting.

For a proof claim, check the actual theorem and its assumptions. Identify any
unfinished dependencies, including `sorryAx`, and distinguish them from
completed proofs. Follow the project's review requirements. See
[assessing evidence](../skills/lean-usage/references/rigor-standards.md).
