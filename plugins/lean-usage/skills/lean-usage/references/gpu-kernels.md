# Searching for and verifying PTX kernels

A generator can explore many candidate kernels while a fixed verifier judges
each one. Start with a narrow family such as elementwise operations on contiguous
buffers. Keep the specification, test oracle and acceptance criteria independent
of the generator. A useful first target is the [backward pass for squared error](gradients.md).

## Define what counts as passing

Freeze the reference function, shapes, layouts, permissible aliasing, alignment,
launch geometry, dtypes, accumulation precision, PTX version and GPU targets.
Define the legal input domain, permitted writes, numerical error rule and performance
baseline. Distinguish a correct result, a counterexample, and an inconclusive run.
An unsupported instruction, timeout or verifier failure leaves the claim open.

1. **Filter cheaply.** Deduplicate candidates. Parse and assemble for the intended
   architecture with the selected CUDA toolchain. Reject unsupported instructions
   and incompatible resource requirements. Save the exact PTX, flags and target.
   [PTX is a virtual ISA](https://docs.nvidia.com/cuda/parallel-thread-execution/).
   Assembly alone establishes no functional property.
2. **Try to falsify.** Run generated code only in an appropriate isolated test
   environment with bounded resources. Compare against an independent oracle on
   small exhaustive cases where feasible, random inputs and held-out edge cases.
   Include partial tiles, nonmultiples of the block size, and extreme values.
   Check launch and completion errors, missing writes and unexpected changes to
   other buffers. Keep minimized failing inputs as regression tests.
3. **Check memory and synchronization.** Use NVIDIA
   [Compute Sanitizer](https://docs.nvidia.com/compute-sanitizer/ComputeSanitizer/index.html)
   tools as applicable. Start with `memcheck`, then consider `initcheck`,
   `racecheck` for shared-memory hazards and `synccheck` for synchronization
   misuse. These inspect executions. A clean run cannot exclude all global-memory
   races, divergent barriers or schedule-dependent results.
4. **Measure viable variants.** Warm up, use [CUDA events](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#timing)
   around the intended stream work, wait for completion, and repeat against the
   baseline under comparable conditions. Separate compilation, transfers and
   kernel execution. Recheck winners on held-out shapes and fresh runs to reduce
   selection bias. Report the timing distribution and device configuration.
5. **Verify the required properties.** Spend expensive verification effort on the
   finalists or prove a parameterized template once and check its side conditions
   for every instantiation. If proof is required, only candidates with adequate
   evidence qualify. Preserve the fastest passing fallback when a faster
   candidate remains unresolved.

## A reusable Lean obligation

For a one-dimensional grid of 128-thread blocks, each valid index has exactly one
block/thread pair under the stated coverage bound. Checked with Lean 4.36.0.

```lean
import Std

/-- A one-dimensional launch covers each valid index exactly once. -/
theorem unique_writer (blocks n i : Nat) (cover : n ≤ blocks * 128) (hi : i < n) :
    ∃ b t : Nat, b < blocks ∧ t < 128 ∧ b * 128 + t = i ∧
      ∀ b' t' : Nat, b' < blocks → t' < 128 → b' * 128 + t' = i → b' = b ∧ t' = t := by
  refine ⟨i / 128, i % 128, ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · intro b' t' _ ht heq
    omega

#print axioms unique_writer
```

The theorem is about natural-number indices. To apply it to a generated kernel,
show that its launch uses these dimensions, its arithmetic and byte offsets do
not wrap, it guards every access with the right bound, and distinct outputs
occupy disjoint valid addresses. Then prove the loaded values and stores implement
the reference. Multiple writers, reductions and atomics require a different
argument about ordering and allowed outcomes.

## Connect the proof to the candidate

Use a semantics for the instructions and memory model actually present. For
example, [TensorLean](https://github.com/TensorLean/TensorLean) targets PTX
correctness, termination and race freedom against tensor specifications. Check
its [supported cases and limitations](https://arxiv.org/abs/2612.05654) for the
kernel at hand. [TxVerify](https://github.com/mlc-ai/tx-verify) separates a shared
PTX model from kernel-specific assumptions. Review those assumptions and the
numeric model before interpreting a result. Neither tool is bundled here.

Before scaling the search, try one small kernel with the same instruction forms,
data types, synchronization and memory spaces as the intended family. Replay a
known example, then check whether the framework can ingest a new candidate and
generate the needed obligations. TensorLean publishes semantics, specifications
and exported proofs. Replaying them alone does not give a proof generator for
arbitrary PTX. For TxVerify, inspect the kernel's `Spec.lean`, `Assumptions.lean`
and `Theorem.lean`. Try a faulty variant such as a missing tail guard. Confirm
that the tests detect it and that the proof obligations expose the missing bound.

For each candidate, bind the checked representation to the actual PTX and launch
parameters. Review the parser, lowering, modeling assumptions and
[Lean dependencies](proof-discipline.md). State whether the theorem covers
all legal shapes and schedules or a specialization. For a cubin or JIT execution,
identify the translation and runtime still trusted. Report correctness evidence
separately from speed on the measured device.
