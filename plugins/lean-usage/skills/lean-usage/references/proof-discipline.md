# Proof development and trust audits

## Fix the target before spending effort

Start from the intended statement, its source and the declaration that will use it.
Check the full elaborated type, including implicit parameters, typeclass arguments,
coercions and quantifier order. Test empty or degenerate cases. Look for hidden
inconsistencies in the hypotheses. If the stated result is false, preserve it and
show a counterexample or explain the needed change.

When a proof stalls, write down the exact residual goal and the facts available
there. Try the closest library result under the intended imports. Distinguish a
missing argument, a type mismatch, a failed automation search and a genuinely
missing mathematical fact. If a change of variables or a stronger induction
hypothesis helps, prove how the original goal follows. For a case split, check
exhaustiveness and that each branch removes an actual obstruction. Report open
cases explicitly. Counting helper declarations or placeholders can obscure them.

## Audit the result that will be used

In a fresh consumer file, import the module through the same public interface a
client uses. For example, with the [reservation example](software-certification.md)
saved as `Reserve.lean` in the import path and built:

```lean
import Reserve

#check @reserve8_refines
#print reserve8_refines
#print axioms reserve8_refines
```

A type check against an independently written expected proposition can catch a
changed contract. For example, in that same file:

```lean
example (s n : UInt8) :
    (reserve8 s n).map UInt8.toNat = reserve s.toNat n.toNat :=
  reserve8_refines s n
```

Check that the referenced definitions also have the intended meaning. Inspect
the proof of a downstream claim to see whether it actually uses the helper.
Importing a module makes declarations available without establishing use.

## Interpret the axiom report

`#print axioms` reports the logical dependencies of the named declaration,
including transitive ones. Repeat it on each exported result in scope. A clean
helper can feed an unfinished theorem. A placeholder elsewhere in the file may
be unrelated. Use a source scan to find cleanup work, then inspect the actual
closure. Compare with the destination's rules and report any assumptions.

| Observation | Interpretation |
|---|---|
| `sorryAx` | An admitted dependency remains. Locate the first unfinished lemma or failed elaboration. Do not claim a complete proof. |
| `propext`, `Classical.choice`, `Quot.sound` | Standard Lean foundations. Some projects impose additional restrictions. |
| Other declared axioms | Inspect each statement, provenance and justification. State which claims are conditional. Never hide an unfinished lemma as an axiom. |
| Generated native axioms or older `Lean.ofReduceBool`, `Lean.ofReduceNat`, `Lean.trustCompiler` dependencies | Identify the computation and disclose compiler trust. Inspect the actual names and types on the pinned release. |

Modern `native_decide` can introduce an axiom per computation. A name can look
like `result._native.native_decide.ax_1`. Do not rely on a fixed list of strings.
A `bv_decide` proof can also rely on native certificate checking, even with a saved
LRAT file. Inspect the [axioms reference](https://lean-lang.org/doc/reference/latest/Axioms/)
and [generated proof guidance](generated-proofs.md). If the intended trust model
excludes native computation, seek a proof by ordinary reduction or reasoning, or
report the unresolved dependency.

An axiom report does not audit the execution path. Inspect foreign calls,
`@[extern]`, `@[implemented_by]`, `unsafe`, `partial` and any native evaluator
involved in the result. Determine which implementations were executed and what
connects them to the logical definitions. See [software certification](software-certification.md).

## Additional checks when assurance matters

[Lean 4.35](https://lean-lang.org/doc/reference/latest/releases/v4.35.0/) introduced
`lake check` and `lake comparator`. Consult `lake help check` and
`lake help comparator` on the pin. These commands can build and execute project
code. Use them only where the project permits that route.

- On Lean 4.36, `lake check` builds and exports default targets, replays the
  export and checks for nonstandard axioms. Confirm coverage of the intended
  modules. `--paranoid` also invokes bundled independent checkers.
- `lake comparator` checks specified solution theorems against a separate
  challenge. It helps detect changed statements when the challenge itself is
  trusted. Review the challenge definitions and permitted assumptions.
- Check platform prerequisites. The default project workflow on 4.36 requires
  a manifest and a Linux environment supporting Bubblewrap. Preserve the
  [security boundary](build-operations.md#security-boundary). If checking an
  existing export via `--from-export`, the result applies to that export alone.
  Establish its provenance separately.

Neither replay nor agreement among checkers establishes that the formal
statement captures the user's intended requirement.
