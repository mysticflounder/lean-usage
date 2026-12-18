# Repository policy for Lean work

## Find the applicable instructions

1. Resolve the target file, its repository, and the Lake package or workspace
   that builds it. In a monorepo or worktree, confirm each from the target's path.
2. Read the instruction files that the host applies to that path, including
   inherited and nested instructions. Follow their pointers to contributor
   guides, build instructions, and any blueprint or spec that defines the result.
   Resolve the instruction chain again when switching checkouts or targets.
3. Confirm the Lean version in `lean-toolchain` and the relevant targets and
   dependencies in the Lake configuration and manifest. Use the destination's
   validation commands and any local rules on proof placeholders, axioms,
   generated files, or publication.
   [Lake reference](https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Lake/).
4. When handing work off, include the target, relevant local requirements,
   expected statement, and how to verify it. Raise an instruction conflict if
   the host's precedence rules leave the required action ambiguous.

## Headers, attribution, and sources

- Follow the destination's license, headers, and contribution policy. Preserve
  existing notices and credit people for their actual contributions. Check the
  destination's disclosure policy when using assisted or generated material.
- Identify the exact result being formalized. Cite the source version and
  theorem, section, or page in the module docs, declaration docstring, or other
  agreed location. For an adaptation, credit the source formalization at a
  stable revision and explain substantive differences when they affect the claim.
- If the project maintains local source copies, use its documented location and
  honor the source's redistribution terms. Use a stable bibliographic citation,
  DOI, or canonical URL that a reader can follow from a clean checkout.
