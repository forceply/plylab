## ADDED Requirements

### Requirement: Deterministic independently compared rule observations
The lab SHALL test complete legal move sets and resulting positions for admitted deterministic Standard and Chess960 cases against independent legal-rule outputs.
#### Scenario: Transition parity
- **GIVEN** a provenance-admitted curated or fixed-seed valid position
- **WHEN** native and JavaScript packages enumerate and play every legal move
- **THEN** canonical UCI, moves2, SAN, resulting position and check state SHALL agree with the independent oracle and exact native and JavaScript Board96 bytes SHALL agree.

### Requirement: Rich PGN and strict error evidence
The lab SHALL distinguish independent common PGN semantic parity from typed attachment fidelity and explicit rejection.
#### Scenario: Rich and adversarial input
- **GIVEN** admitted PGN trees and malformed or raw-byte edge cases
- **WHEN** native and WASM codecs read and serialize admitted material and the native strict and passthrough interfaces process adversarial cases
- **THEN** typed lines, independently representable trees and NAGs SHALL agree, expected strict failures SHALL reject, and passthrough SHALL preserve all bytes.
- **AND** deliberately planted wrong move, omitted legal move and lost attachment cases SHALL fail independent verification.

### Requirement: Ordered native query equivalence and independent format witness
The lab SHALL compare shared query semantics on admitted common projections, preserving source ID convention and explicit unsupported states.
#### Scenario: Cross-driver queries
- **GIVEN** an independently authored common database projection
- **WHEN** applicable published drivers query metadata, exact positions, pagination and opening continuations
- **THEN** ordered ordinal membership, exact counts and continuations SHALL agree with the independent reference and unsupported projection SHALL reject.
#### Scenario: Extended official Scid witness
- **GIVEN** a pinned, separate official Scid executable
- **WHEN** it creates an SI4 from admitted material and reopens a ScidVault-generated SI4
- **THEN** independent exported semantics and supported driver queries SHALL agree without linking or copying restricted implementation code.

### Requirement: Bounded differential cadence and comparable diagnostic timing
The lab SHALL run small deterministic PR checks and a separately scheduled or explicitly invoked extended matrix with raw evidence.
#### Scenario: Common legal-set timing
- **GIVEN** independently verified equivalent legal UCI outputs
- **WHEN** warmed complete legal UCI set generation is timed across actual published engines
- **THEN** the harness SHALL retain every sample, workload identity and environment and label the measurement as diagnostic, without comparing different operations or claiming a universal ranking.
