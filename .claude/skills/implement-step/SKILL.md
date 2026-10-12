---
name: implement-step
description: Implement one stubbed CardioSight function or class against its data contract, test first.
argument-hint: "[dotted.path, e.g. cardiac.simpson.disc_diameters]"
disable-model-invocation: true
---

Implement `cardiosight.$ARGUMENTS`.

1. Read the stub's signature and docstring, the matching row in `docs/ARCHITECTURE.md`, and any
   related entries in `docs/DECISIONS.md`. If the contract is ambiguous or an Open decision blocks
   the work, stop and ask before writing code.
2. Write or extend tests in the mirrored path under `tests/`, using synthetic data with an
   analytic expected value. Remove the `xfail` marker if the test targets this stub.
3. Implement the function without changing its signature (CLAUDE.md rule 5). Keep units in
   millimetres and document array shapes.
4. Run `/verify` and fix failures that belong to this change.
5. Summarise what you implemented, the test cases, and anything the package owner should review.
   Do not commit unless asked.
