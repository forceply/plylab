# Independent canonical rating diagnosis (not performance qualification)
Initial strict raw source header/tree digest differed from previous export in run 52624283751. The exact two-arm diagnostic run 52625243888, source 494e6ce, was downloaded and verified against GitHub ZIP SHA256 9ad69c8039ada0f024ce118e77b71fe8f5d0b17ca25a5fb5dbf54f4871e2c086 and every inner hash. It pinned the 25,000 CC0 public games (1,658,987 plies).
- 34 source BlackElo and 18 WhiteElo tags contained literal '?'; both writers omit these missing ratings.
- Every other source header and all 25,000 complete variation, comment and NAG trees agree independently. Old and current exports are byte-identical and full canonical typed digests agree.
- This is exactly the documented owning parser/writer contract: both published PgnVault driver 0.3.2 (interchange.rs:298–310, 786–793) and 0.4.1 (327–339, 1175–1182) parse '?' to Fact::Missing and omit missing rating on canonical serialization.
- Future paired timed run normalizes only literal '?' in the two observed source Elo tags, asserts 34/18 counts and the independent raw and canonical digests, retains all other header facts and complete tree. No other token, numeric rating, or output header is normalized. Source-byte parity is not claimed; canonical byte parity across the two arms is checked separately.

Original source and export remain publicly reacquirable through the documented 25K corpus and registry writers; no large data stored in Git. This diagnostic is not an official performance result.
