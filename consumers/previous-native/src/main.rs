#![forbid(unsafe_code)]
use chessdb::{
    GameId, MoveNumbering,
    query::{self as q, QueryPages},
    read::{
        OpeningCount, OpeningPreparationLimits, OpeningRows, OpeningStatistics,
        PreparedOpeningExplorer, SearchCount,
    },
    record::{Cancel, Game},
    text::TextMatch,
};
use gigachess::{Board, Move};
use pgnvault_driver::{PgnInterchangeConfig, read_pgn_games_bytes};
use plybyte::{NativeDatabase, NativeOptions, ProfileOptions};
use serde_json::json;
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, fs, io::Cursor, path::Path, time::Instant};
fn digest(b: &[u8]) -> String {
    format!("{:x}", Sha256::digest(b))
}
fn parse(bytes: &[u8], c: &Cancel) -> Vec<Game> {
    let mut games = Vec::new();
    read_pgn_games_bytes(
        bytes,
        &PgnInterchangeConfig::strict_canonical_interchange(),
        c,
        |g| {
            games.push(g);
            Ok(())
        },
    )
    .unwrap();
    games
}
fn ids(p: &q::Page) -> Vec<u64> {
    p.ids.iter().map(|x| x.0).collect()
}
fn exact(b: &Board) -> q::Query {
    q::Query::new(q::Expr::atom(q::RecordAtom::Exists(
        q::PositionSearch::new(
            q::Expr::atom(q::BoardAtom::Exact(q::ExactPosition::from_board(b))),
            q::Window::new(
                1,
                1,
                1,
                MoveNumbering::Relative,
                q::VariationScope::Mainline,
            )
            .unwrap(),
        )
        .unwrap(),
    )))
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    assert_eq!(a.len(), 4, "input.pgn fresh-db output.pgn");
    let input = fs::read(&a[1]).unwrap();
    let c = Cancel::default();
    let start = Instant::now();
    let mut stages = BTreeMap::new();
    let mut parsed = parse(&input, &c);
    assert_eq!(parsed.len(), 3);
    stages.insert("parse_ns", start.elapsed().as_nanos());
    let t = Instant::now();
    let expected_main = [
        vec![1804u16, 2356, 1350, 2745],
        vec![1804, 2226, 1350, 2803],
        vec![1739, 2291, 1674, 2868],
    ];
    for (g, expected) in parsed.iter_mut().zip(expected_main) {
        let mut b = Board::startpos();
        let words = g.line.moves.iter().map(|n| n.word).collect::<Vec<_>>();
        assert_eq!(words, expected);
        for w in words {
            b.play(Move::from_word(w)).unwrap();
        }
    }
    stages.insert("legal_replay_ns", t.elapsed().as_nanos());
    let t = Instant::now();
    let path = Path::new(&a[2]);
    assert!(!path.exists());
    let db =
        NativeDatabase::create(path, ProfileOptions::BALANCED, NativeOptions::default()).unwrap();
    let r = db.import_pgn(Cursor::new(&input), 16, &c).unwrap();
    assert_eq!(r.committed, 3);
    db.close();
    stages.insert("build_import_close_ns", t.elapsed().as_nanos());
    let t = Instant::now();
    let db = NativeDatabase::open_read_only(path, NativeOptions::default()).unwrap();
    stages.insert("reopen_ns", t.elapsed().as_nanos());
    let mut b = Board::startpos();
    b.play(Move::from_word(1804)).unwrap();
    let target = q::ExactPosition::from_board(&b);
    let req = q::PageRequest::new(2).unwrap().with_total();
    let mut exported = Vec::new();
    let t = Instant::now();
    let query_results = db.read(&c, |s| {
        assert_eq!(s.count()?, 3);
        for (i, g) in parsed.iter_mut().enumerate() {
            let rec = s.record(GameId((i + 1) as u64))?;
            g.header.id = rec.game.header.id;
            assert_eq!(&rec.game, g, "typed Game mismatch after reopen at {i}");
        }
        let all = q::Query::new(q::Expr::True);
        let first = QueryPages::page(s, &all, &req, q::Cancellation::default())?;
        assert_eq!(ids(&first), vec![1, 2]);
        assert_eq!(first.exact_total, Some(3));
        let second_req = q::PageRequest::new(2).unwrap().after(first.next.clone().unwrap()).with_total();
        let second = QueryPages::page(s, &all, &second_req, q::Cancellation::default())?;
        assert_eq!(ids(&second), vec![3]);
        assert_eq!(second.exact_total, Some(3));
        let mq = q::Query::new(q::Expr::atom(q::RecordAtom::Metadata(q::MetadataAtom::Text {
            field: q::TextField::Event, mode: TextMatch::Exact, value: "Shared B".into(),
        })));
        let mp = QueryPages::page(s, &mq, &req, q::Cancellation::default())?;
        assert_eq!(ids(&mp), vec![2]);
        assert_eq!(SearchCount::query_count(s, &mq)?, 1);
        let pos = exact(&b);
        let pp = QueryPages::page(s, &pos, &req, q::Cancellation::default())?;
        assert_eq!(ids(&pp), vec![1, 2]);
        assert_eq!(pp.exact_total, Some(2));
        let count = s.opening_count(&all, &target)?;
        assert_eq!(count, 2);
        let stats = s.opening_statistics(&all, &target)?;
        let next = stats.continuations.iter().map(|(m,v)| (m.unwrap(), v.count)).collect::<BTreeMap<_,_>>();
        assert_eq!(next,BTreeMap::from([(2226u16,1u64),(2356,1)]));
        let rows = s.opening_rows(&all, &target, &req)?;
        assert_eq!(rows.page.ids, vec![GameId(1), GameId(2)]);
        let prepared = s.prepare_opening(&all, &target, OpeningPreparationLimits::default())?;
        assert_eq!(s.prepared_opening_count(&prepared)?,count);
        assert_eq!(s.prepared_opening_statistics(&prepared)?.continuations, stats.continuations);
        Ok(json!({"all_ids":[1,2,3],"metadata_shared_b":ids(&mp),"position_e4":ids(&pp),"opening_count":count,"opening_continuations":next}))
    }).unwrap();
    stages.insert("read_typed_queries_explorer_ns", t.elapsed().as_nanos());
    let t = Instant::now();
    db.read(&c, |s| s.export_pgn(&mut exported)).unwrap();
    db.close();
    stages.insert("export_ns", t.elapsed().as_nanos());
    let t = Instant::now();
    let mut round = parse(&exported, &c);
    for (g, p) in round.iter_mut().zip(&parsed) {
        g.header.id = p.header.id;
    }
    assert_eq!(round, parsed, "canonical PGN typed roundtrip mismatch");
    stages.insert("native_reparse_ns", t.elapsed().as_nanos());
    fs::write(&a[3], &exported).unwrap();
    let current = env!("CARGO_PKG_NAME") == "plylab-current-native-consumer";
    println!(
        "{}",
        json!({"schema_version":1,"case_id":"shared-pgn-rich-001","cohort":if current {"current-native-2026-12-29"} else {"previous-plybyte-030-native-pgn-032"},"status":"pass-native-only-await-independent-oracle","input_sha256":digest(&input),"export_sha256":digest(&exported),"games":3,"mainline_plies":12,"query":query_results,"stage_ns":stages,"scope":"scoped published native import/query/export correctness; timings not performance claim"})
    );
}
