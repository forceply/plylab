#![forbid(unsafe_code)]
use chessdb::{
    GameId,
    record::{Cancel, Game},
};
use pgnvault_core::CanonicalWriterConfig;
use pgnvault_driver::{
    DriverIngestConfig, PgnDatabase, PgnInterchangeConfig, read_pgn_games_bytes,
};
use plybyte::{NativeDatabase, NativeOptions, ProfileOptions};
use serde_json::json;
use std::{fs, io::Cursor, path::Path};
fn parse(bytes: &[u8], c: &Cancel) -> Vec<Game> {
    let mut out = vec![];
    read_pgn_games_bytes(
        bytes,
        &PgnInterchangeConfig::strict_canonical_interchange(),
        c,
        |g| {
            out.push(g);
            Ok(())
        },
    )
    .unwrap();
    out
}
fn equals(input: &[Game], output: &[Game]) {
    assert_eq!(input.len(), output.len());
    for (i, (a, b)) in input.iter().zip(output).enumerate() {
        let mut a = a.clone();
        a.header.id = b.header.id;
        assert_eq!(&a, b, "record {i}");
    }
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let root = Path::new(&a[1]);
    let out = Path::new(&a[2]);
    let c = Cancel::default();
    let mut results = vec![];
    for name in ["native-parity", "checked-export-rich"] {
        let input = fs::read(root.join(format!("{name}.pgn"))).unwrap();
        let expected = parse(&input, &c);
        if name == "checked-export-rich" {
            let negative = out.join("default-null-rejection.pgn");
            fs::write(&negative, &input).unwrap();
            assert!(PgnDatabase::open_path(&negative, DriverIngestConfig::default()).is_err());
        }
        let mut pgn_output = vec![];
        let pgn_source = out.join(format!("{name}-source.pgn"));
        fs::write(&pgn_source, &input).unwrap();
        let mut cfg = DriverIngestConfig::compact();
        cfg.replay = pgnvault_core::ReplayConfig::interchange();
        let db = PgnDatabase::open_path(&pgn_source, cfg.clone()).unwrap();
        assert_eq!(
            db.export_passthrough_for_snapshot(db.snapshot()).unwrap(),
            input
        );
        db.export_canonical_to_writer(
            db.snapshot(),
            CanonicalWriterConfig::default(),
            &mut pgn_output,
        )
        .unwrap();
        equals(&expected, &parse(&pgn_output, &c));
        drop(db);
        let reopened = PgnDatabase::open_path(&pgn_source, cfg.clone()).unwrap();
        assert_eq!(
            reopened
                .export_passthrough_for_snapshot(reopened.snapshot())
                .unwrap(),
            input
        );
        drop(reopened);
        fs::write(out.join(format!("{name}-driver.pgn")), &pgn_output).unwrap();
        let mut prior_output = None;
        for (profile, opt) in [
            ("compact", ProfileOptions::COMPACT),
            ("balanced", ProfileOptions::BALANCED),
            ("extended", ProfileOptions::EXTENDED),
        ] {
            let path = out.join(format!("{name}-{profile}.pbyte"));
            let db = NativeDatabase::create(&path, opt, NativeOptions::default()).unwrap();
            let r = db.import_pgn(Cursor::new(&pgn_output), 2, &c).unwrap();
            assert_eq!(r.committed, expected.len() as u64);
            db.close();
            let db = NativeDatabase::open_read_only(&path, NativeOptions::default()).unwrap();
            let mut result = vec![];
            db.read(&c, |s| {
                assert_eq!(s.count()?, expected.len() as u64);
                for (i, g) in expected.iter().enumerate() {
                    let rec = s.record(GameId((i + 1) as u64))?;
                    equals(std::slice::from_ref(g), std::slice::from_ref(&rec.game));
                }
                s.export_pgn(&mut result)
            })
            .unwrap();
            db.close();
            equals(&expected, &parse(&result, &c));
            if let Some(ref prior) = prior_output {
                assert_eq!(prior, &result);
            } else {
                prior_output = Some(result.clone());
            }
            fs::write(out.join(format!("{name}-{profile}.pgn")), result).unwrap();
            results.push(json!({"fixture":name,"profile":profile,"games":expected.len(),"typed_roundtrip":true,"source_passthrough":true}));
        }
    }
    println!("{}", json!(results));
}
