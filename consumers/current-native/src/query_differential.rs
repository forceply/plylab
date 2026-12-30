#![forbid(unsafe_code)]
use chessdb::{
    MoveNumbering,
    query::{self as q, QueryPages},
    read::{OpeningCount, OpeningStatistics},
    record::{
        Cancel,
        records::{PlayableRecord, RecordAttributes},
    },
    text::TextMatch,
};
use gigachess::{Board, Move};
use pgnvault_driver::{
    DriverIngestConfig, PgnDatabase, PgnInterchangeConfig, read_pgn_games_bytes,
};
use plybyte::{NativeDatabase, NativeOptions, ProfileOptions};
use serde_json::{Value, json};
use std::{collections::BTreeMap, fs, io::Cursor, path::Path};

fn inspect<S: QueryPages + OpeningCount + OpeningStatistics>(
    s: &S,
    offset: u64,
    facts: bool,
) -> Value {
    let all = q::Query::new(q::Expr::True);
    let alpha = q::Query::new(q::Expr::atom(q::RecordAtom::Metadata(
        q::MetadataAtom::Text {
            field: q::TextField::Event,
            mode: TextMatch::Exact,
            value: "Alpha".into(),
        },
    )));
    let mut e4 = Board::startpos();
    e4.play(Move::from_word(1804)).unwrap();
    let mut trans = Board::startpos();
    for san in ["d4", "Nf6", "Nf3", "d5"] {
        let mv = gigachess::san::san_to_move(&trans, san).unwrap();
        trans.play(mv).unwrap();
    }
    let query = |b: &Board| {
        q::Query::new(q::Expr::atom(q::RecordAtom::Exists(
            q::PositionSearch::new(
                q::Expr::atom(q::BoardAtom::Exact(q::ExactPosition::from_board(b))),
                q::Window::new(
                    1,
                    20,
                    1,
                    MoveNumbering::Relative,
                    q::VariationScope::Mainline,
                )
                .unwrap(),
            )
            .unwrap(),
        )))
    };
    let pages = |q: &q::Query| {
        let mut ids = Vec::new();
        let mut observed_total = None;
        let mut token = None;
        for _ in 0..9 {
            let mut req = q::PageRequest::new(2).unwrap().with_total();
            if let Some(t) = token {
                req = req.after(t);
            }
            let p = QueryPages::page(s, q, &req, q::Cancellation::default()).unwrap();
            if let Some(n) = observed_total {
                assert_eq!(p.exact_total, Some(n));
            } else {
                observed_total = p.exact_total;
            }
            ids.extend(
                p.ids
                    .iter()
                    .map(|x| x.0.checked_sub(offset).expect("wrong source ID base") + 1),
            );
            token = p.next;
            if token.is_none() {
                break;
            }
        }
        assert!(token.is_none(), "unbounded/looping page");
        assert_eq!(observed_total, Some(ids.len() as u64));
        assert!(ids.windows(2).all(|p| p[0] < p[1]));
        ids
    };
    let opening = |b: &Board| {
        let target = q::ExactPosition::from_board(b);
        let count = s.opening_count(&all, &target).unwrap();
        let stats = s.opening_statistics(&all, &target).unwrap();
        let continuations = stats
            .continuations
            .iter()
            .map(|(m, v)| (m.unwrap(), v.count))
            .collect::<BTreeMap<_, _>>();
        json!({"count":count,"continuations":continuations})
    };
    let mut result = json!({"all":pages(&all),"event_alpha":pages(&alpha),"position_e4":pages(&query(&e4)),"position_transposition":pages(&query(&trans)),"opening_e4":opening(&e4),"opening_transposition":opening(&trans)});
    if facts {
        let rating = q::Expr::atom(q::RecordAtom::Metadata(q::MetadataAtom::Rating {
            side: q::PlayerSide::White,
            kind: q::RatingKind::ELO,
            min: Some(2400),
            max: None,
        }));
        let missing = q::Expr::atom(q::RecordAtom::Metadata(q::MetadataAtom::Missing(
            q::Field::Rating(q::PlayerSide::White, q::RatingKind::ELO),
        )));
        let present = q::Expr::atom(q::RecordAtom::Metadata(q::MetadataAtom::Present(
            q::Field::Rating(q::PlayerSide::White, q::RatingKind::ELO),
        )));
        let event = q::Expr::atom(q::RecordAtom::Metadata(q::MetadataAtom::Text {
            field: q::TextField::Event,
            mode: TextMatch::Exact,
            value: "Alpha".into(),
        }));
        let pos = q::Expr::atom(q::RecordAtom::Exists(
            q::PositionSearch::new(
                q::Expr::atom(q::BoardAtom::Exact(q::ExactPosition::from_board(&e4))),
                q::Window::new(
                    1,
                    20,
                    1,
                    MoveNumbering::Relative,
                    q::VariationScope::Mainline,
                )
                .unwrap(),
            )
            .unwrap(),
        ));
        let qrating = q::Query::new(rating.clone());
        result["facts"] = json!({
            "rating_high":pages(&qrating),
            "rating_not_high":pages(&q::Query::new(rating.clone().negate())),
            "missing_rating":pages(&q::Query::new(missing.clone())),
            "present_rating":pages(&q::Query::new(present)),
            "rating_or_alpha":pages(&q::Query::new(rating.clone().or(event))),
            "rating_and_e4":pages(&q::Query::new(rating.clone().and(pos.clone()))),
            "not_rating_and_e4":pages(&q::Query::new(rating.clone().negate().and(pos))),
            "missing_or_high":pages(&q::Query::new(missing.or(rating)))
        });
        let req = q::PageRequest::new(2).unwrap().with_total();
        let first = QueryPages::page(s, &all, &req, q::Cancellation::default()).unwrap();
        let wrong = req.clone().after(first.next.unwrap());
        let err = QueryPages::page(s, &qrating, &wrong, q::Cancellation::default()).unwrap_err();
        assert!(
            format!("{err:?}").contains("CursorQueryMismatch"),
            "{err:?}"
        );
        let canceled = || true;
        let err = QueryPages::page(s, &all, &req, q::Cancellation(Some(&canceled))).unwrap_err();
        assert!(format!("{err:?}").contains("Cancelled"), "{err:?}");
        let invalid = q::Query::new(q::Expr::True.or(q::Expr::atom(q::RecordAtom::Metadata(
            q::MetadataAtom::Rating {
                side: q::PlayerSide::White,
                kind: q::RatingKind::ELO,
                min: Some(2500),
                max: Some(2200),
            },
        ))));
        let err = QueryPages::page(s, &invalid, &req, q::Cancellation::default()).unwrap_err();
        assert!(format!("{err:?}").contains("Invalid"), "{err:?}");
        result["errors"] =
            json!({"cursor_query_mismatch":true,"pre_cancelled":true,"invalid_hidden_leaf":true});
    }
    result
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let facts = a.get(3).is_some_and(|s| s == "--facts");
    let input = fs::read(&a[1]).unwrap();
    let dir = Path::new(&a[2]);
    let c = Cancel::default();
    let mut records = Vec::new();
    read_pgn_games_bytes(&input, &PgnInterchangeConfig::default(), &c, |g| {
        let attributes = RecordAttributes::authored(&g).unwrap();
        records.push(PlayableRecord {
            game: g,
            attributes,
        });
        Ok(())
    })
    .unwrap();
    assert_eq!(records.len(), 8);
    // The independent fixture deliberately uses representable draw results.
    // A separate mutation proves an unfinished distinction cannot silently
    // disappear when projecting into SI4.
    let unsupported_input = std::str::from_utf8(&input).unwrap().replace("1/2-1/2", "*");
    let mut unsupported = Vec::new();
    read_pgn_games_bytes(
        unsupported_input.as_bytes(),
        &PgnInterchangeConfig::default(),
        &c,
        |g| {
            let attributes = RecordAttributes::authored(&g).unwrap();
            unsupported.push(PlayableRecord {
                game: g,
                attributes,
            });
            Ok(())
        },
    )
    .unwrap();
    let reject_path = dir.join("unrepresentable-scid");
    let error = scidvault::si4_export::create(&reject_path, unsupported.into_iter().map(Ok), &c)
        .unwrap_err();
    assert!(format!("{error:?}").contains("SCID4 score distinction"));
    assert!(!reject_path.exists());

    let (pgn, receipt) =
        PgnDatabase::from_reader(Cursor::new(&input), DriverIngestConfig::default()).unwrap();
    assert_eq!(receipt.committed, 8);
    use chessdb::read::Database as _;
    let pgn = pgn.read(&c, |s| Ok(inspect(s, 0, facts))).unwrap();
    let path = dir.join("query.pbyte");
    assert!(!path.exists());
    let db =
        NativeDatabase::create(&path, ProfileOptions::BALANCED, NativeOptions::default()).unwrap();
    assert_eq!(
        db.import_pgn(Cursor::new(&input), 4, &c).unwrap().committed,
        8
    );
    db.close();
    let db = NativeDatabase::open_read_only(&path, NativeOptions::default()).unwrap();
    let ply = db.read(&c, |s| Ok(inspect(s, 1, facts))).unwrap();
    db.close();
    let scid_path = dir.join("native-scid");
    assert_eq!(
        scidvault::si4_export::create(&scid_path, records.into_iter().map(Ok), &c).unwrap(),
        8
    );
    let read_scid = |p: &Path| {
        let db = scidvault::Database::open(p, scidvault::Options::default(), &c).unwrap();
        db.read(&c, |s| Ok(inspect(s, 0, facts))).unwrap()
    };
    let scid = read_scid(&scid_path.join("database.si4"));
    assert_eq!(pgn, ply);
    assert_eq!(pgn, scid);
    let independent_scid = a.get(3).filter(|_| !facts).map(|p| read_scid(Path::new(p)));
    if let Some(ref x) = independent_scid {
        assert_eq!(x, &pgn);
    }
    println!(
        "{}",
        json!({"pgnvault":pgn,"plybyte":ply,"scidvault":scid,"official_scid":independent_scid,"id_convention":{"PgnVault":0,"PlyByte":1,"ScidVault":0},"projection":"all mainline standard, source ordinal 1..8","unsupported_unfinished_rejected_before_publication":true})
    );
}
