# Handing off a Lean verification task

Give the reviewer enough information to reproduce the claim from the source.
Use only the items relevant to the task.

- **Claim.** Identify the requirement, intended users, declaration and hypotheses.
  Explain any difference between the formal statement and the requirement.
- **Scope.** Give the revision, package, toolchain, imports, affected targets,
  and applicable build and review instructions.
- **Evidence.** Supply the commands run, observed results and warnings, axiom
  report for the exported theorem, and any generated inputs needed for replay.
- **Open work.** State the first unresolved goal and context, missing assumptions,
  implementation links, or skipped checks. Include counterexamples and useful
  failed approaches when they would save the reviewer work.

For an independent review, compare the actual theorem and its definitions with
the original requirement, reproduce the relevant checks, and review the
[trust assumptions](proof-discipline.md). Report discrepancies in either
direction, including a theorem stronger than the requirement, and the scope of
the review. Redact private paths, identifiers and data from shared logs.
