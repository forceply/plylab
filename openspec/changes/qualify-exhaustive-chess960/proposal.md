## Why
The existing seeded differential validates complete legal transitions from sampled Chess960 positions, but only samples a few starts and explicit castling topologies. Exhaustively checking the 960 indexed starts and finite king/rook castling topology catches wire identity, parsing and move legality defects that random corpus replays miss.

## What changes
Add a separately attributed immutable MIT SFEN fixture, mathematically regenerate every indexed start, verify equivalent Shredder/X-FEN rights, independently compare complete legal transitions and same typed PGN castling semantics across actual published Rust and JS/WASM. Isolate the GPL python-chess oracle as an independent process; no competitor source copying or production dependency changes. Keep the bounded lane in dedicated hosted CI with exact raw receipts and no timing or universal coverage claims.
