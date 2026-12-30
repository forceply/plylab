# Rich ChessBase reader differential receipt

Exact implementation b0529b402b8e70ef989862ef573ee6b39df0fffa; [hosted qualification 52695414341](https://github.com/forceply/plylab/actions/runs/52695414341) both jobs green (163081908743, 163081909076). All original artifact SHA256SUMS verified independently and retained with raw JSON/PGN output, source member checksums and comparator executable identity. No competitor source or binary redistributed.

## Published CBVault 0.10.0

Native and WASM full annotated PGN agree for all 19 records: classic one, modern two, revision5 eight, revision6 eight. Independent concrete facts pass: mainline e4 e5 Nf3 with c5 alternative, root/main comment, distinct alternative before/after comment and NAG, Chess960 position zero followed by d4, all eight ordered quotation-fixture games and the quote/follow-up annotation attached to first move of game four. Revision5 and revision6 export bytes identical. No production bug observed within this scope. Fixture raw-coordinate differences are explained in the design; no silent normalization of logical attachment.

## Separate competitor observation

oschess cbtool at f3c8b88ecac269c6e84f42d385daa17ac6182b5c, isolated executable built with Rust 1.98.1, public pgn CLI only; all four process exits zero. Classic and modern rich authored facts matched exactly, including Chess960 start, moves and alternative annotation coordinates. Revision5/6 returned all eight games in the correct order, exact ordered mainline moves, quoted players, event and year and the following text.

There is, however, a specific observable output-profile difference in game four of both revisions. CBVault's PGN includes authored quoted source *Example source* and annotator *Example annotator*; oschess's PGN omits both and places the following comment before the quotation text. The strict oracle emitted the first missing-field name in both cases; independent examination of raw retained outputs confirmed both missing fields and the altered ordering. This is an exact scoped output discrepancy, not proof that the competitor loses metadata internally or fails a promised identical PGN export profile. The competitor suite reports the discrepancy, never represents those two cases as parity.

No timing at this tiny fixture size. Nested multiple-branch, graphics, wider Chess960 and malformed quotation coverage remain separate work.
