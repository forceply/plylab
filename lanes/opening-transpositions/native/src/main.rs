#![forbid(unsafe_code)]
use chessdb::{
    MoveNumbering,
    query::{self as q, QueryPages},
    read::{Database as _, OpeningCount, OpeningStatistics},
    record::{
        Cancel,
        records::{PlayableRecord, RecordAttributes},
    },
};
use gigachess::{Board, Move, fen::parse_fen, san::move_to_san};
use pgnvault_driver::{
    DriverIngestConfig, PgnDatabase, PgnInterchangeConfig, read_pgn_games_bytes,
};
use plybyte::{NativeDatabase, NativeOptions, ProfileOptions};
use serde_json::{Value, json};
use std::{collections::BTreeMap, fs, io::Cursor, path::Path};

fn epd(b: &Board) -> String {
    let fen = b.to_fen();
    let mut fields = fen.split_whitespace();
    let piece = fields.next().unwrap();
    let turn = fields.next().unwrap();
    let rights = fields.next().unwrap();
    format!(
        "{piece} {turn} {rights} {}",
        b.legal_en_passant()
            .map_or_else(|| "-".to_owned(), |sq| sq.to_string())
    )
}
fn checked_board(b: &Board) -> String {
    let wire = b.to_board96().unwrap();
    let copy = Board::from_board96(&wire).unwrap();
    assert_eq!(copy.to_board96().unwrap(), wire);
    assert_eq!(copy.to_fen(), b.to_fen());
    epd(b)
}
fn inspect<S: QueryPages + OpeningCount + OpeningStatistics>(
    s: &S,
    offset: u64,
    witnesses: &[Value],
) -> Vec<Value> {
    let all = q::Query::new(q::Expr::True);
    witnesses
        .iter()
        .map(|w| {
            let epd = w["epd"].as_str().unwrap();
            let b = parse_fen(&format!("{epd} 0 1")).unwrap();
            let target = q::ExactPosition::from_board(&b);
            let query = q::Query::new(q::Expr::atom(q::RecordAtom::Exists(
                q::PositionSearch::new(
                    q::Expr::atom(q::BoardAtom::Exact(target.clone())),
                    q::Window::new(
                        1,
                        36,
                        1,
                        MoveNumbering::Relative,
                        q::VariationScope::Mainline,
                    )
                    .unwrap(),
                )
                .unwrap(),
            )));
            let mut token = None;
            let mut ids = Vec::new();
            let mut total = None;
            for _ in 0..128 {
                let mut req = q::PageRequest::new(31).unwrap().with_total();
                if let Some(t) = token {
                    req = req.after(t);
                }
                let page = QueryPages::page(s, &query, &req, q::Cancellation::default()).unwrap();
                if let Some(t) = total {
                    assert_eq!(page.exact_total, Some(t));
                } else {
                    total = page.exact_total;
                }
                ids.extend(
                    page.ids
                        .into_iter()
                        .map(|i| i.0.checked_sub(offset).unwrap() + 1),
                );
                token = page.next;
                if token.is_none() {
                    break;
                }
            }
            assert!(token.is_none());
            assert!(ids.windows(2).all(|p| p[0] < p[1]));
            assert_eq!(total, Some(ids.len() as u64));
            let count = s.opening_count(&all, &target).unwrap();
            let stats = s.opening_statistics(&all, &target).unwrap();
            let continuations = stats
                .continuations
                .iter()
                .map(|(m, v)| {
                    (
                        m.map_or_else(|| "terminal".to_owned(), |m| m.to_string()),
                        v.count,
                    )
                })
                .collect::<BTreeMap<_, _>>();
            assert_eq!(count, ids.len() as u64);
            assert_eq!(stats.total, continuations.values().sum::<u64>());
            json!({"epd":epd,"ids":ids,"count":count,"continuations":continuations})
        })
        .collect()
}
fn main() {
    let args: Vec<String> = std::env::args().collect();
    let input = fs::read(&args[1]).unwrap();
    let expected: Value = serde_json::from_slice(&fs::read(&args[2]).unwrap()).unwrap();
    let witnesses = expected["witnesses"].as_array().unwrap();
    let scratch = Path::new(&args[3]);
    fs::create_dir(scratch).unwrap();
    let c = Cancel::default();
    let mut rows = Vec::new();
    let mut records = Vec::new();
    let mut roundtrips = 0;
    read_pgn_games_bytes(
        &input,
        &PgnInterchangeConfig::strict_canonical_interchange(),
        &c,
        |game| {
            let mut b = Board::startpos();
            let mut words = vec![];
            let mut sans = vec![];
            let mut epds = vec![checked_board(&b)];
            for n in &game.line.moves {
                let m = Move::from_word(n.word);
                words.push(n.word);
                sans.push(move_to_san(&b, m).unwrap().to_string());
                b.play(m).unwrap();
                epds.push(checked_board(&b));
            }
            roundtrips += epds.len();
            rows.push(json!({"id":rows.len()+1,"words":words,"sans":sans,"epds":epds}));
            let attributes = RecordAttributes::authored(&game).unwrap();
            records.push(PlayableRecord { game, attributes });
            Ok(())
        },
    )
    .unwrap();
    assert_eq!(rows.len(), 3865);
    assert_eq!(&rows, expected["rows"].as_array().unwrap());
    let (pgn, report) =
        PgnDatabase::from_reader(Cursor::new(&input), DriverIngestConfig::default()).unwrap();
    assert_eq!(report.committed, rows.len() as u64);
    let mut drivers = BTreeMap::new();
    drivers.insert(
        "pgnvault",
        pgn.read(&c, |s| Ok(inspect(s, 0, witnesses))).unwrap(),
    );
    let path = scratch.join("scid");
    assert_eq!(
        scidvault::si4_export::create(&path, records.into_iter().map(Ok), &c).unwrap(),
        rows.len() as u64
    );
    let scid = scidvault::Database::open(
        &path.join("database.si4"),
        scidvault::Options::default(),
        &c,
    )
    .unwrap();
    drivers.insert(
        "scidvault",
        scid.read(&c, |s| Ok(inspect(s, 0, witnesses))).unwrap(),
    );
    for (name, profile) in [
        ("plybyte-compact", ProfileOptions::COMPACT),
        ("plybyte-balanced", ProfileOptions::BALANCED),
        ("plybyte-extended", ProfileOptions::EXTENDED),
    ] {
        let path = scratch.join(format!("{name}.pbyte"));
        let db = NativeDatabase::create(&path, profile, NativeOptions::default()).unwrap();
        assert_eq!(
            db.import_pgn(Cursor::new(&input), 4, &c).unwrap().committed,
            rows.len() as u64
        );
        db.close();
        let db = NativeDatabase::open_read_only(&path, NativeOptions::default()).unwrap();
        drivers.insert(name, db.read(&c, |s| Ok(inspect(s, 1, witnesses))).unwrap());
        db.close();
    }
    println!(
        "{}",
        json!({"rows":rows,"drivers":drivers,"board96_roundtrips":roundtrips})
    );
}
