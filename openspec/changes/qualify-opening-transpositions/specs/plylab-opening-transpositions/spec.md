## ADDED Requirements
### Requirement: Independently qualified opening transpositions
PlyLab SHALL verify cross-driver position identity and opening continuation behavior over immutable lawful opening definitions.

#### Scenario: Different legal move orders reach the same position
- **GIVEN** curated CC0 source SAN paths and independent legal replay
- **WHEN** published ForcePly readers generate Move2, canonical SAN, Board96 and legal-EP position identity
- **THEN** independently expected path transitions and normalized position keys SHALL match without inferring identity from opening names.

#### Scenario: Cross-driver query and opening continuation parity
- **GIVEN** fictional shared standard-mainline storage records and independently derived exact witnesses
- **WHEN** each qualified driver queries paginated position membership and opening statistics
- **THEN** source-ordered IDs, exact totals, counts, terminal and nonterminal continuation buckets SHALL agree with independent expectations.

#### Scenario: Provenance and planted mismatches
- **GIVEN** immutable source files, derived artifacts and published package identities
- **WHEN** the exact qualification runner executes
- **THEN** content and lock hashes SHALL verify and deliberately wrong move, identity, membership and count results SHALL be rejected.
