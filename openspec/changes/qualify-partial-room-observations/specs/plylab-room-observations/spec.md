## ADDED Requirements
### Requirement: Independent partial tournament observation qualification
PlyLab SHALL qualify experimental caller-supplied partial room observations without treating derived standings as official results.

#### Scenario: Unambiguous matches and incomplete scores
- **GIVEN** a fictional team event with mixed board colors and a completed and incomplete round
- **WHEN** exact published native and WASM packages derive partial observations
- **THEN** independent scores, board attribution, final and provisional match status and complete output parity SHALL hold.

#### Scenario: Conflicting occurrences and explicit identity scope
- **GIVEN** authored duplicates, conflicting IDs, ambiguous round linkage and invalid participant/team relationships
- **WHEN** the explicit partial observation API derives tables using declared identity scope
- **THEN** accepted and quarantined counts SHALL conserve each source occurrence, identical repeats SHALL score once, unambiguous results SHALL remain, and uncertain ranks SHALL not appear authoritative.

#### Scenario: Resource refusal and wrong-output control
- **GIVEN** a deliberately insufficient bound or a planted wrong scoring/conservation result
- **WHEN** the exact runner validates outputs
- **THEN** resource refusal SHALL be typed and the independent expectations SHALL reject the planted wrong outputs.
