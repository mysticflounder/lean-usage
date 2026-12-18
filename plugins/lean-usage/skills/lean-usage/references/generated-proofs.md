# Generated proofs and artifacts

## Preserve the trust boundary

Keep the input and its encoding, generator, certificate, Lean checker and
soundness theorem, and final consumer identifiable. Inspect the statement of the
final theorem and the encoding lemma it uses. When a checker reads external
data, make sure the checked instance is the one in the theorem. Audit the final
declaration with `#print axioms`, paying particular attention to `sorryAx`,
custom axioms, and dependencies introduced by native evaluation. See
[Proof discipline](proof-discipline.md).

## Deterministic generation

Record the input identity, generator version, and invocation. Generate twice in
clean output directories and compare the bytes. Sort unordered traversals, make
numbering stable, and keep paths, timestamps, and hostnames out of output. Fix
generated source in the emitter so the next run preserves the change.

## Reduce elaboration cost

Profile representative modules, including the slowest ones. Use narrow imports,
direct constructor or match terms where large tactic scripts dominate, and
explicit instances where synthesis is expensive. Inspect large generated
literals if elaboration dominates replay. Compact data, bounded batches, or
independent helper lemmas can keep individual declarations manageable. Measure
the aggregate build again and check that its statement and axiom dependencies
remain as intended. See [Build performance](build-performance.md) and
[Sharding](sharding.md).

## Bank large SAT certificates

For supported `BitVec` and `Bool` goals, import `Std.Tactic.BVDecide` and try
`bv_decide?` to obtain a replay script. A call such as `bv_check "proof.lrat"`
uses the LRAT file beside the Lean source. Replay uses the saved solver result
and relies on Lean's code generator to verify the certificate.
[Lean tactic reference](https://lean-lang.org/doc/reference/latest/Tactic-Proofs/Tactic-Reference/).

For an externally encoded SAT instance, retain the complete chain from the
mathematical claim to the certificate.

1. Preserve the exact DIMACS CNF and record the solver command and certificate
   format. Select a format the converter and checker support. A text-only
   parser needs text DRAT.
2. Check the certificate against the CNF and against the checker's supported
   proof rules. For example, when converting DRAT to LRAT for a RUP-only
   checker, check that the conversion verified the proof and produced no RAT
   steps. Solver settings alone cannot establish the proof shape.
3. If renumbering LRAT clause IDs, preserve the source-clause mapping and
   rewrite both hints and deletions. Replay the resulting certificate against
   the exact CNF. Avoid inserting dummy clauses to fill sparse IDs since a
   parser or checker may discard them and shift the mapping.
4. For long proofs, split replay into batches with proved state transitions.
   Compose every batch in order from the initial clause database through the
   derivation of the empty clause. Keep the actual CNF and initial clause
   numbering consistent across generation and replay.
5. Connect the UNSAT result to the intended theorem. To rule out a mathematical
   witness, show that any such witness gives a satisfying assignment for the
   exact encoded CNF. Audit the final Lean declaration's axiom dependencies.

Record the artifacts and checks with the [certificate-bank workflow](freezing-certificate-banks.md).
See the sibling [DRAT-to-Lean skill](../../drat-to-lean/SKILL.md) for certificate pipeline guidance.

## Compiled environment caches

Treat an `.olean` as a compiled Lean environment. Use the matching Lean and Lake
toolchain and let Lake validate freshness. Track module source, transitive
imports, dependencies, build options, and files read during elaboration, such
as LRAT certificates. Track generator inputs in the step that produces the Lean
source. Preserve the build artifacts and metadata required by the target and
toolchain.

Use Lake or the dependency's supported cache when practical. For a custom cache,
verify checksums against a trusted manifest at restore time and exercise a normal
build. Test changes to source, imports, options, and the toolchain, and check that
damaged data is rejected. Audit the final theorem's axiom dependencies after
restoration as you would after a fresh build.
