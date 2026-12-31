# Design Principles (Falsifiable Tie-Breakers)

Avoid platitudes (e.g., "write clean code" or "value quality"). Every principle must tell agents how to resolve a real conflict:

> **When A and B conflict, choose A because [concrete lesson or risk].**

## Core Product Tie-Breakers
- **When delivery speed and tenant data isolation conflict, choose tenant data isolation** because one cross-tenant leak destroys customer trust permanently.
- **When adding a new abstraction and keeping a simple narrow change conflict, choose the simple narrow change** unless the pattern is already verified in 3+ places.
- **When guessing an ambiguous requirement and pausing to ask the Boss conflict, choose pausing to ask the Boss (1 question + recommended option)** because building the wrong feature wastes full verification cycles.
- **When adding prose to `AGENTS.md` and writing a deterministic lint/type/script check conflict, choose the deterministic check** because prose burns context tokens on every turn and is unenforceable.
