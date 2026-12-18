# Contributing to mathlib or FLT

Use the destination's current guidelines and nearby code for the version you
are editing. Apply these conventions in other repositories when they adopt them.

## Mathlib

- Follow the mathlib naming scheme. Proof names use `snake_case`, propositions
  and types generally use `UpperCamelCase`, and other terms of types generally
  use `lowerCamelCase`. Check the naming guide for instances and local
  exceptions. [Mathlib naming conventions](https://mathlib.org/contribute/naming.html).
- Match the upstream file header, import layout, module docs, and formatting.
  Mathlib's style guide specifies a 100-character line limit. It prefers
  `fun x ↦ ...` for named function arguments. Use precise imports and check
  the module's public imports and declarations when it uses `module`.
  [Mathlib style guide](https://mathlib.org/contribute/style.html).
- Document definitions and explain substantive theorems. Keep documentation
  focused on the API, mathematical terminology, and source references. Follow
  the guide's coverage rules for routine lemmas and tactics.
  [Mathlib documentation guide](https://mathlib.org/contribute/doc.html).
- Reuse nearby abstractions and choose proof steps that convey the mathematical
  argument. When a rewrite or simplification relies on specific lemmas, make
  them easy to identify. Run the checks required by upstream and follow its
  pull request process.
  [Mathlib contribution guide](https://mathlib.org/contribute/how-to-contribute.html).

## Imperial College London FLT project

- Check the task description and any corresponding blueprint entry before
  changing statements or file placement. Use the checkout's configured linters
  and consult its pre-push script for Lean and blueprint checks. The current
  FLT configuration enables mathlib's standard linter set.
  [FLT blueprint](https://imperialcollegelondon.github.io/FLT/blueprint/),
  [Lake configuration](https://github.com/ImperialCollegeLondon/FLT/blob/main/lakefile.toml),
  [pre-push checks](https://github.com/ImperialCollegeLondon/FLT/blob/main/scripts/run_before_push.sh).
- Use FLT's contributor guide for issue assignment, pull requests, and review.
  [FLT contribution guide](https://github.com/ImperialCollegeLondon/FLT/blob/main/CONTRIBUTING.md).
