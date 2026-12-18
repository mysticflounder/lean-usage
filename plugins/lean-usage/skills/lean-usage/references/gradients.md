# Verifying gradients and backward kernels

Separate the mathematical derivative, the algorithm that computes it, and the
floating-point implementation. A forward kernel can be correct while its backward
kernel silently drops a contribution.

## Specify the derivative

- For a real scalar loss on a real Hilbert space use `HasGradientAt loss g x`.
  This proves differentiability there with gradient `g`. In mathlib
  [`gradient`](https://leanprover-community.github.io/mathlib4_docs/Mathlib/Analysis/Calculus/Gradient/Basic.html)
  can return zero at a nondifferentiable point, so equality to that value alone
  can hide a missing derivative.
- For a vector output use `HasFDerivAt f D x` with the continuous linear map
  `D`. A forward rule computes the Jacobian-vector product `D v`. A reverse
  rule should return the vector-Jacobian product `B x w` for *every* incoming
  cotangent `w`. In real inner-product spaces prove
  `⟪B x w, v⟫ = ⟪w, D v⟫` for every direction `v`. Establish that `D` is the
  derivative of the intended forward map independently. Two mutually consistent
  but wrong rules can pass an adjoint test.
- State the domain, inner product, active arguments, tensor axes, loss reduction
  and treatment of ties and kinks. A chosen ReLU backward value at zero is a
  convention. If claiming a subgradient, prove the corresponding inequality.

## Worked examples

For the sum of squared errors against a fixed target, the backward formula below
computes the real gradient. The theorem works for real Hilbert spaces, including
finite Euclidean vectors. Both examples are separate files checked with Lean
and mathlib 4.33.1.

```lean
import Mathlib.Analysis.Calculus.Gradient.Basic
import Mathlib.Analysis.InnerProductSpace.Calculus

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E] [CompleteSpace E]

noncomputable def backward (x target : E) : E := (2 : ℝ) • (x - target)

theorem backward_correct (x target : E) :
    HasGradientAt (fun z : E ↦ ‖z - target‖ ^ 2) (backward x target) x := by
  rw [hasGradientAt_iff_hasFDerivAt]
  convert! ((hasFDerivAt_id (𝕜 := ℝ) x).sub_const target).norm_sq using 1
  ext v
  simp [backward]

#print axioms backward_correct
```

Here `backward` is a mathematical definition. For a mean over `N > 0` elements,
include the factor `1 / N`. For a scalar upstream cotangent `w`, scale by `w`.
Both differences matter when testing a fused backward pass.

### Broadcasted mean squared error

Here one scalar prediction is reused across a nonempty batch. The proof takes
the derivative of the loss multiplied by an arbitrary upstream weight. It sums
every contribution to the shared scalar and divides by the output count. The
type `Fin (n + 1)` rules out an empty mean.

```lean
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Data.Real.Basic

theorem broadcast_mse {n : ℕ} (y : Fin (n + 1) → ℝ) (x w : ℝ) :
    HasDerivAt (fun z ↦ w * ((∑ i, (z - y i) ^ 2) / (n + 1 : ℝ)))
      (w * ((∑ i, 2 * (x - y i)) / (n + 1 : ℝ))) x := by
  apply HasDerivAt.const_mul
  apply HasDerivAt.div_const
  apply HasDerivAt.fun_sum
  intro i _
  simpa [Pi.pow_def] using ((hasDerivAt_id' x).sub_const (y i)).pow 2

#print axioms broadcast_mse
```

A kernel that takes just the last contribution, divides by the input count of
one, or assumes `w = 1` can disagree with this rule. For general broadcasting,
sum back over precisely the expanded axes for each active argument.

## Connect the algorithm

For automatic differentiation, prove each primitive's rule, compose using the
chain rule, and prove the reverse traversal accumulates every path through shared
values. For `y = x * x`, differentiating either use of `x` alone loses half the
answer. Broadcasts need a sum back over the expanded axes. Check transposes,
saved intermediates, in-place updates, masks and any recomputation assumptions.
[TorchLean's autograd proofs](https://lean-dojo.github.io/TorchLean/blueprint/Automatic-Differentiation/Autograd-Proofs/)
illustrate this approach for supported graphs over the reals.

For a [generated PTX kernel](gpu-kernels.md), relate tensor indices to addresses,
prove that each contribution is accumulated as specified, and account for all
permitted reduction orders. Specify which real inputs the stored numbers denote,
then bound error for the implemented formats, rounding, fused operations and
intermediate precision. Explicitly exclude or handle overflow, NaNs, infinities
and subnormals. A proof over exact reals leaves this numerical obligation open.

## Test before investing in a proof

Compare against a separate high-precision implementation. For scalar `L`, compare
`⟪g, v⟫` with `(L(x + h v) - L(x - h v)) / (2 h)`. For a vector output use the
scalarization `L(z) = ⟪w, f(z)⟫`. Check several directions, non-unit upstream
seeds, individual coordinates on small shapes and multiple step sizes. Hold
randomness fixed. Avoid crossing a kink unless testing the chosen convention.
Large steps introduce truncation error and very small steps amplify roundoff.

Use absolute tolerance near zero and a justified relative tolerance away from it.
Exercise repeated inputs, singleton dimensions, tail tiles and sums with cancellation.
Save failing inputs, seeds, dtypes, error metrics and the candidate revision.
[Directional gradient checks](https://docs.jax.dev/en/latest/_autosummary/jax.test_util.check_grads.html)
can find mistakes quickly. Passing samples supplies empirical evidence only.
