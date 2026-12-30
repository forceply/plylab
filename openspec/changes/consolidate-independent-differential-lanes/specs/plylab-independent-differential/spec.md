## ADDED Requirements
### Requirement: Combined independent differential acceptance
PlyLab SHALL retain the independently qualified partial room, opening transposition and exhaustive Chess960 lanes and shall verify their combined exact revision before accepting integration.

#### Scenario: Preserve independent provenance and tests
- **GIVEN** three independent immutable lane receipts and lawful source manifests
- **WHEN** those lane branches are consolidated
- **THEN** their input identities, test-only independent oracles, complete expected outputs, refusal conditions and lane workflow definitions SHALL remain auditable and unchanged.

#### Scenario: Exact combined qualification
- **GIVEN** one immutable integration revision
- **WHEN** all three lane workflows run against that revision
- **THEN** all three required outcomes and independent receipt comparisons SHALL be recorded, and unrelated success SHALL not substitute for a missing lane result.
