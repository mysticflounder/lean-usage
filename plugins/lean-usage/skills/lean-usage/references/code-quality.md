# Lean code review

Match the destination's toolchain, neighboring code, and
[repository policy](repository-policy.md). For contributions to mathlib or FLT,
consult their [upstream conventions](mathlib-flt-idiom.md).

## Names, documentation, and interfaces

- Name declarations for the mathematical objects or statements they represent.
  Use the surrounding namespace for shared context, established project
  terminology where it exists, and stable parameter names for indexed data.
  Preserve existing names when callers depend on them.
- Give a new or substantially changed public interface a docstring that explains
  its role, relevant hypotheses, or conventions. Introduce a new module with a
  short account of its scope and principal results. Follow the repo's
  documentation conventions for elementary lemmas and generated declarations.
- Expose a declaration when it serves a caller or a deliberate library use.
  Keep proof bookkeeping local. An `Internal` namespace organizes names. Check
  actual visibility with `private` or, in files using `module`, the module's
  visibility and import rules.
  [Lean module reference](https://lean-lang.org/doc/reference/latest/Source-Files-and-Modules/).
- Review new imports, instances, notation, and simp lemmas for their effects on
  downstream elaboration. Preserve theorem statements and existing consumers
  when refactoring. Give a public lemma the weakest hypotheses that express the
  intended result and fit the surrounding API.

## Warnings and checks

- Fix warnings caused by the change. Scope any justified suppression to the
  specific linter and the smallest affected area. Explain unusual suppressions
  and resource overrides in context.
- Inspect the diff for unintended public declarations, changed hypotheses,
  weakened checks, and incomplete proofs. Use the destination's configured
  linters and the [build workflow](build-operations.md) to check the affected
  modules and consumers. For proof trust, use Lean's dependency reporting and
  the [proof review guidance](proof-discipline.md).
