## ADDED Requirements
### Requirement: Combined independent differential acceptance
PlyLab SHALL retain the independently qualified partial room, opening transposition, exhaustive Chess960 and official SI4/SI5 cross-format query lanes and shall verify their combined exact revision before accepting integration.

#### Scenario: Preserve independent provenance and tests
- **GIVEN** four independent immutable lane receipts and lawful source manifests
- **WHEN** those lane branches are consolidated
- **THEN** their input identities, test-only independent oracles, complete expected outputs, refusal conditions and lane workflow definitions SHALL remain auditable and unchanged.

#### Scenario: Exact combined qualification
- **GIVEN** one immutable integration revision
- **WHEN** all four lane workflows run against that revision
- **THEN** all four required outcomes and independent receipt comparisons SHALL be recorded, and unrelated success SHALL not substitute for a missing lane result.

#### Scenario: Expanded umbrella triggers all preserved lanes
- **GIVEN** an umbrella proposal update for consolidated qualification
- **WHEN** that update is pushed or included in a pull request
- **THEN** all four existing lane workflows SHALL be eligible to execute while their test steps, runner matrices, sources and oracle gates remain unchanged.
