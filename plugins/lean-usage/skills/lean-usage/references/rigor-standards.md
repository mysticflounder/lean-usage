# Matching a claim to its evidence

Describe the strongest claim justified by the available evidence. State the
domain, assumptions and open questions in ordinary language. Follow any review
or release process defined by the destination.

| Evidence | What to report |
|---|---|
| An elaborated statement with a placeholder | The statement type-checks. Identify the missing proof. |
| A checked Lean proof | Give the declaration, its meaning, imports, toolchain and [axiom dependencies](proof-discipline.md). Explain any difference from the original requirement. |
| A conditional result | Name the assumption and who or what is expected to establish it. |
| An exhaustive finite check | Identify the domain, checker and coverage argument. Justify any reduction from a broader claim. |
| A test, benchmark or numerical experiment | Give the inputs, oracle, measurements and environment. Report the limits of sampling or numerical precision. |
| A failed tactic, timeout or inconclusive solver run | Record the remaining question. A failed search provides no counterexample by itself. |

## Review questions

- Does the conclusion address the intended input range and all observable
  outcomes? Look for vacuous hypotheses, missing branches and hidden defaults.
- Does the result establish more than the report says? Look for hypotheses the
  proof never uses, a checked domain wider than the stated one, and a
  conditional assumption already proved elsewhere in the project.
- Would a deliberately incorrect implementation still meet the contract? Try
  replacing it with a constant, an unconditional failure or an identity map.
- Does the proof use a faithful model of the input and operations? Review
  conversions, normalization, rounding and representation choices.
- Can a reader identify the checked version and reproduce the result? Record
  the exact invocation and dependencies when reproducibility matters. For
  external evidence see [certificate replay](freezing-certificate-banks.md).
- Which checks were actually performed? Distinguish author review, independent
  review, kernel replay and any project-specific acceptance process.
