## ADDED Requirements
### Requirement: Rich shared storage roundtrip
PlyLab SHALL verify rich shared PGN interchange through durable PgnVault and all admitted PlyByte storage profiles.
#### Scenario: Rich interchange reopen
- **GIVEN** exact admitted rich PGN fixtures with annotation trees and nonstandard starts
- **WHEN** PgnVault exports source and canonical views, and PlyByte imports, closes, reopens and exports the canonical records
- **THEN** untouched passthrough SHALL match the source bytes, full typed records and independently expected semantic output SHALL remain equal, and profile export bytes SHALL agree.
