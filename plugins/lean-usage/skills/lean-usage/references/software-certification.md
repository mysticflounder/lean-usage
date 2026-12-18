# Certifying software with Lean

Pick the artifact and the claim before choosing a verification method. Ask what a
caller can observe, including rejection, failure, state changes and termination.
If "certification" refers to a particular standard, identify the required evidence
and review process separately. A Lean theorem alone does not confer accreditation.

| Intended claim | Evidence to construct |
|---|---|
| A Lean function implements a requirement | A theorem quantifying over the actual definition and inputs, plus a review of the specification |
| An optimized program preserves behavior | A refinement theorem relating inputs, outputs, failures and effects to the reference |
| One proposed output is valid | A checker, a theorem that acceptance implies the property, and evidence of acceptance on these exact inputs |
| External code or a deployed artifact is correct | The relevant semantics and a chain from the exact artifact to the theorem, with each assumed link disclosed |

## 1. Specify observable behavior

Write a contract that would reject a plausible wrong program. Check that the
preconditions are satisfiable. Cover empty, boundary, invalid and exceptional cases.
For example, a reservation function that always fails satisfies "if it succeeds,
stock is conserved." The equivalences below also require success whenever stock
suffices. Asking for exactly the remaining stock must succeed with zero left.

The first two Lean blocks form one file in order. The state example is a separate
file. All use Lean 4.36.0 and its standard library.

```lean
import Std

/-- Reserve units if enough remain. -/
def reserve (stock request : Nat) : Option Nat :=
  if request ≤ stock then some (stock - request) else none

/-- Successful reservations account for every unit in the initial stock. -/
theorem reserve_some (s n r : Nat) :
    reserve s n = some r ↔ r + n = s := by
  unfold reserve
  split <;> simp <;> omega

/-- Failure occurs exactly when stock is insufficient. -/
theorem reserve_none (s n : Nat) :
    reserve s n = none ↔ s < n := by
  simp [reserve]

#print axioms reserve_some
#print axioms reserve_none
```

## 2. Relate the machine representation to the model

Natural subtraction truncates at zero. Unsigned byte subtraction can wrap. This
implementation tests the bound **before** subtracting, then uses that fact to
justify the conversion. Mapping the result through `UInt8.toNat` preserves failure
as well as the successful value.

```lean
/-- Reserve stock stored in one byte, rejecting underflow. -/
def reserve8 (s n : UInt8) : Option UInt8 :=
  if n ≤ s then some (s - n) else none

theorem reserve8_refines (s n : UInt8) :
    (reserve8 s n).map UInt8.toNat = reserve s.toNat n.toNat := by
  simp only [reserve8, reserve, UInt8.le_iff_toNat_le]
  split
  next h => simp [UInt8.toNat_sub_of_le s n (UInt8.le_iff_toNat_le.mpr h)]
  · rfl

#print axioms reserve8_refines
```

To use this result for wider input, prove the caller checks the range *before*
narrowing. Converting 256 to a byte already loses information. Also check signedness,
intermediate widths, shifts, division, indexing and target-dependent word sizes.
See [fixed-precision integers](https://lean-lang.org/doc/reference/latest/Basic-Types/Fixed-Precision-Integers/).
For bit-level rewrites consider `BitVec` and the [SAT replay workflow](generated-proofs.md).
For floating point, specify rounding, exceptional inputs and an error criterion.
Real-number identities alone cannot justify reassociation.

## 3. Verify state and effects

A small pure core plus an explicit state transition often lets you prove the
interesting part without modeling an operating system. For monadic code, specify
the initial state, return value and final state. This example proves both that
the caller sees the old count and that the stored count increases once.

```lean
import Std
open Std.WP

/-- Return the old counter and advance it by one. -/
def tick : StateM Nat Nat := do
  let n ← get
  set (n + 1)
  return n

set_option experimental.vcgen true in
theorem tick_spec (n : Nat) :
    ⦃fun s => s = n⦄ tick ⦃fun r s => r = n ∧ s = n + 1⦄ := by
  vcgen [tick] with finish

#print axioms tick_spec
```

Lean 4.35 introduced [`vcgen`](https://lean-lang.org/doc/reference/latest/The--vcgen--tactic/).
The local option acknowledges its experimental status in 4.36. The tactic uses
weakest-precondition rules to generate proof obligations. Supply missing callee
specifications locally, for example `vcgen [helper_spec]`, and inspect the
remaining conditions. Older developments can use `Std.Do` and `mvcgen`. Check
the [4.35 changes](https://lean-lang.org/doc/reference/latest/releases/v4.35.0/)
before porting triples, imports or notation.

- For loops, relate the processed prefix, accumulator and untouched region. Prove
  initialization, preservation, exit and any early-return branches. For recursive
  code, supply a decreasing measure when structural recursion is insufficient.
- Check what the chosen semantics says about exceptions and divergence. A result
  conditional on returning leaves termination open. A state theorem alone says
  nothing about concurrent callers, crashes or persistence.
- For I/O, define the permitted environment behaviors and observable events. Move
  assumptions about files, devices or services into explicit interface contracts
  and test the adapters against those contracts.

## 4. Connect external code

For an existing implementation, prefer reasoning over the actual source or a
generated representation with documented semantics. For example, for supported
Rust code, [Aeneas](https://github.com/AeneasVerif/aeneas) can translate Charon's
intermediate representation to Lean. Pin both tools, the crate revision, features
and target. Regenerate the translation, inspect unsupported operations and assumed
library specifications, and prove the property about the translated definitions.
State what justifies trusting the translation. A handwritten port leaves a separate
equivalence obligation. For generated GPU code see [PTX kernel search](gpu-kernels.md)
and [verifying gradients](gradients.md).

For a stateful refinement, define a relation between concrete and abstract states.
Show that initialization establishes it, each allowed concrete step matches an
allowed abstract behavior and preserves the relation, and observed results agree.
Include error paths, permitted nondeterminism, and progress where required.
A simulation that allows unlimited silent steps may still allow divergence.

## 5. Report exactly what is certified

Record the requirement, input domain, source revision, toolchain and dependencies,
theorem names, [axiom audit](proof-discipline.md), replay commands and results.
Identify assumptions about translation, compiler, runtime, foreign calls, hardware
and deployment configuration. Tie binary claims to a reproducible build or an
identified artifact and the evidence connecting it to the proof. Rerun the affected
checks when code, specifications or that connection changes.

For the example above a defensible result is *For every pair of byte inputs,
`reserve8` agrees after widening with `reserve`, including rejection. The proof
covers Lean definitions. Validation of wider inputs and compiled execution remain
outside the result.* Report integration tests and benchmarks separately.
