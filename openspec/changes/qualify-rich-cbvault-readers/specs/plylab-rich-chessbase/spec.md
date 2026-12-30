## ADDED Requirements
### Requirement: Independent rich ChessBase read qualification
PlyLab SHALL compare independently authored variation and nonstandard start semantics across admitted native and portable reader boundaries.
#### Scenario: Rich source fixture
- **GIVEN** lawful classic and modern variation, Chess960 and versioned quotation fixtures
- **WHEN** published native and portable readers export annotated records
- **THEN** exact bytes SHALL agree, independent branch placement and start identity SHALL match, and subsequent annotations and ordered records SHALL be preserved.
#### Scenario: Competitor rich comparison
- **GIVEN** a pinned separate documented executable
- **WHEN** it produces output for the admitted rich fixture
- **THEN** independent checks SHALL classify actual supported facts and discrepancies without hiding unsupported semantics or inferring broader parity.
