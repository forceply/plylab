## ADDED Requirements
### Requirement: Exhaustive indexed Chess960 starts and adversarial castling
PlyLab SHALL compare actual published engines with independently expected Chess960 semantics for all indexed start positions and a finite castling-edge topology.
#### Scenario: All indexed starts
- **WHEN** the pinned MIT Scharnagl start fixture is admitted
- **THEN** all 960 unique rows match independent mathematical generation in index order and independently parsed Shredder/X-FEN rights, with complete legal transitions and exact Rust/JS Board96/move2 identity.
#### Scenario: Castling topology
- **WHEN** both colors' reachable king and partner rook file pairs are tested with isolated rights
- **THEN** stationary king/rook, crossing/swap, clear, blocked and attacked king-transit cases have complete legal move/SAN/word/successor/check validation against the independent oracle.
#### Scenario: Typed PGN castling
- **WHEN** the clear castle is represented as Chess960 PGN with each equivalent rights spelling
- **THEN** actual published Rust and WASM parsing/re-emission preserves typed moves and independent start/tree semantics.
#### Scenario: Evidence and boundaries
- **WHEN** qualification runs
- **THEN** exact registry identities, source license/digests, generated input, raw outputs and oracle result are retained; mismatches fail and independently executed comparators are not incorporated as production dependencies.
