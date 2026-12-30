## ADDED Requirements
### Requirement: Independent SI4 and SI5 typed read equivalence
PlyLab SHALL validate the actual released native read driver against independently created SI4/SI5 databases on bounded authored inputs.
#### Scenario: Independently constructed source
- **WHEN** the same authored Standard PGN is imported into fresh SI4 and SI5 by a pinned official Scid executable
- **THEN** the exact independently compared typed projection and full body move words are checked, and any unrepresentable source distinction is explicitly reported rather than silently normalized.
#### Scenario: Missing metadata and exact body count
- **WHEN** queries include missing/known Elo, three-valued negation, ordered cursors, opening statistics, and 0/1023/1024/1025 body lengths
- **THEN** both exact published drivers match independent facts, all body-length aliases remain separate, invalid/cancelled/cursor-mismatch operations reject, and a planted modulo alias fails.
#### Scenario: Provenance and scope
- **WHEN** the bounded hosted check runs
- **THEN** exact format bytes digests, official reference identity, public registry identity, source/export and raw typed/oracle outputs are retained without incorporating the GPL comparator or claiming SI5 production writing or universal speed.
