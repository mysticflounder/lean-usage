---
name: lean-usage
description: "Use for Lean 4 proofs, theorem search, Lake and lake-build diagnostics, mathlib upgrades, axiom audits, or software verification and certification with Lean. Includes refinement, generated PTX kernels, and gradient verification."
---

# Lean 4 in practice

Start with the claim the user wants to establish. A type error, a missing proof,
a program contract and a release audit need different evidence. Read only the
references relevant to the task.

## Establish the context

- Locate the actual Lake package, target module and downstream users. Read the
  applicable [repository instructions](references/repository-policy.md), `lean-toolchain`,
  `lakefile.toml` or `lakefile.lean`, and dependency pins. Follow the target's build,
  review and trust rules. A standalone file may have no Lake project.
- **Treat elaboration as code execution.** Before opening unfamiliar input in a
  Lean-enabled editor or running Lean or Lake, review its source, build files and
  dependencies. Initializers, tactics, native code and `#eval` can execute. Limit
  privileges and use appropriate [isolation](references/build-operations.md#security-boundary).
- In a trusted project, compare `lean --version` and `lake --version` at the project
  root with the pin. Check local help and declarations before using newer features.
  Preserve the pins during ordinary repairs. For deliberate changes see
  [upgrades and vendoring](references/vendoring.md).

## Develop or repair a proof

1. **Check the statement.** Read the elaborated goal, hypotheses and expected type
   at the failing position in the editor or Lean language server. Resolve the first
   relevant diagnostic. Preserve the declaration's meaning and interface. If a
   statement looks false, test boundary cases and try to prove a counterexample.
2. **Find the closest existing result.** Start with nearby proofs and the project's
   declarations, then the imported libraries. Use go-to-definition, a local index,
   `exact?`, `apply?` or a type search when available. A source fallback is
   `rg -g '*.lean' 'List\.reverse_reverse|theorem reverse_reverse' .` and, for
   mathlib, a search in its pinned checkout. Avoid sending private goals to
   external search services without authorization.
3. **Check applicability in the consumer.** Inspect `#check @List.reverse_reverse`
   or the candidate's actual name under the intended imports. Match binders,
   coercions, instances and side conditions. Try `exact` or `simpa using` there.
   A search hit in another checkout can have a different type or import path.
4. **Choose a proof step from the goal.** Inspect the new goals after each change.
   For a stuck proof, isolate the first missing fact or strengthen the induction
   hypothesis. Keep a useful lemma connected to the result it supports.

| Goal or symptom | First moves |
|---|---|
| Unexpected elaboration or instance | Check the expected type, use `#check @name` or `#synth`, and inspect notation scopes. Localize type annotations. |
| Definitional equality or rewriting | Try `rfl`, `change`, `rw`, or `simp [definition]`. Use `simp?` to inspect the lemmas used. |
| Branches or recursion | Use `cases` or `split`. For recursion, generalize changing accumulators before induction or use `fun_induction` on the recursive call. |
| Arithmetic | Use `omega` for linear `Nat`/`Int` goals. With mathlib, consider `ring` for polynomial identities or `linarith` for linear inequalities. |
| Interacting equalities and implications | Try `grind` with relevant local lemmas. Inspect suggestions such as `grind?` where supported. |
| Closed decidable proposition | Try `decide`. For expensive reductions consider `decide +kernel` where supported. Review [computation trust](references/proof-discipline.md) before switching to native evaluation. |

Replace exploratory queries with maintainable proofs. Keep imports and automation
local where practical. Check the [tactic reference](https://lean-lang.org/doc/reference/latest/Tactic-Proofs/Tactic-Reference/)
against the project's version. See [code quality](references/code-quality.md) and,
when contributing upstream, [mathlib and FLT conventions](references/mathlib-flt-idiom.md).

## Verify software

For a program, start with **which implementation, which inputs, and which
observable behavior**. Read [software certification](references/software-certification.md)
for checked Lean examples, stateful `do` programs, machine arithmetic, external
source, and release evidence.

- State success and failure behavior independently of the implementation. Prove
  the executable definition meets the contract, or prove it refines a simpler model.
- For non-Lean code, identify the semantics and the link between the actual source
  and the model. For a binary, also account for compilation and the runtime.
  Describe an unproved link as a limitation of the result.
- For [PTX kernel search](references/gpu-kernels.md), distinguish assembly,
  testing, benchmarking and proofs about the generated instructions. For
  [gradient verification](references/gradients.md), connect the backward rule
  to the derivative and check finite-precision behavior separately.
- For a solver result or a computed witness, see [generated proofs](references/generated-proofs.md).
  A proof about one output and a proof about every run answer different questions.

## Build and validate

Use the project's authorized build route. With this plugin, `lake-build` stands for
the wrapper command supplied by SessionStart. Append the target directly.

```sh
lake-build MyProject.Parser   # named module or target
lake-build                    # package default targets
```

Without hooks, see [wrapper invocation and single-file checks](references/build-operations.md#lake-build).
For an unwrapped Lake project, the underlying build command is `lake build <target>`.
Respect no-build instructions. A file outside the default targets' import closure
needs a separate check. Validate the edited module and relevant downstream targets
against unchanged sources. Review diagnostics, warnings and applicable tests.

- For slow checks, [profile before raising budgets](references/build-performance.md).
  Consider [splitting modules](references/sharding.md) when measurements justify it.
- For proof assurance, [inspect the exported theorem and its axioms](references/proof-discipline.md).
  For archived artifacts, check [identity and replay](references/freezing-certificate-banks.md).
- Report what was established, what ran and any open goals, assumptions or skipped
  checks. Use the [evidence guide](references/rigor-standards.md) for a review or
  the [handoff checklist](references/review-handoff.md) for another reviewer.
