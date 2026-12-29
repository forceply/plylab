#![forbid(unsafe_code)]
use chessdb::{
    GameId, MoveNumbering,
    query::{self as q, QueryPages},
    read::{Database as _, OpeningCount, OpeningStatistics, RecordRead},
    record::{
        Cancel, Game,
        records::{PlayableRecord, RecordAttributes},
    },
};
use gigachess::{Board, Move};
use pgnvault_driver::{
    DriverIngestConfig, PgnDatabase, PgnInterchangeConfig, read_pgn_games_bytes,
};
use serde_json::json;
use std::{collections::BTreeMap, fs, io::Cursor, path::Path};
fn parse(input: &[u8], cancel: &Cancel) -> Vec<Game> {
    let mut result = Vec::new();
    read_pgn_games_bytes(
        input,
        &PgnInterchangeConfig::strict_canonical_interchange(),
        cancel,
        |game| {
            result.push(game);
            Ok(())
        },
    )
    .unwrap();
    result
}
fn words(game: &Game) -> Vec<u16> {
    game.line.moves.iter().map(|x| x.word).collect()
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
    assert_eq!(a.len(), 4, "fixture-directory pgInput scratch");
    let fixture = Path::new(&a[1]);
    let scratch = Path::new(&a[3]);
    let cancel = Cancel::default();
    let input = fs::read(&a[2]).unwrap();
    let parsed = parse(&input, &cancel);
    let expected = [
        vec![1804u16, 2356, 1350, 2745],
        vec![1804, 2226, 1350, 2803],
        vec![1739, 2291, 1674, 2868],
    ];
    let mut wire = vec![];
    for (g, expected) in parsed.iter().zip(&expected) {
        assert_eq!(&words(g), expected);
        let mut b = Board::startpos();
        let mut steps = vec![json!({"fen":b.to_fen(),"board96":b.to_board96().unwrap().to_vec()})];
        for w in expected {
            b.play(Move::from_word(*w)).unwrap();
            steps.push(json!({"fen":b.to_fen(),"board96":b.to_board96().unwrap().to_vec()}));
        }
        wire.push(json!({"words":expected,"steps":steps}));
    }
    let mut b = Board::startpos();
    b.play(Move::from_word(1804)).unwrap();
    let query = exact(&b);
    let all = q::Query::new(q::Expr::True);
    let page_req = q::PageRequest::new(25).unwrap().with_total();
    let position = q::ExactPosition::from_board(&b);
    let (db, report) =
        PgnDatabase::from_reader(Cursor::new(&input), DriverIngestConfig::default()).unwrap();
    assert_eq!(report.committed, 3);
    assert!(db.write_profiles().is_empty());
    db.read(&cancel, |s| {
        let p = QueryPages::page(s, &query, &page_req, q::Cancellation::default())?;
        assert_eq!(p.exact_total, Some(2));
        assert_eq!(p.ids, vec![GameId(0), GameId(1)]);
        assert_eq!(s.opening_count(&all, &position)?, 2);
        Ok(())
    })
    .unwrap();
    // SI4 accepts an explicitly authored standard-mainline projection; no unsupported source metadata is silently erased.
    let projected = parsed
        .iter()
        .map(|g| {
            let mut g = g.clone();
            g.line.initial_comments.clear();
            for n in &mut g.line.moves {
                n.alternatives.clear();
                n.annotation.before.clear();
                n.annotation.after.clear();
                n.annotation.nags.clear();
            }
            let attributes = RecordAttributes::authored(&g).unwrap();
            PlayableRecord {
                game: g,
                attributes,
            }
        })
        .collect::<Vec<_>>();
    let destination = scratch.join("scid");
    assert_eq!(
        scidvault::si4_export::create(&destination, projected.iter().map(Ok), &cancel).unwrap(),
        3
    );
    let scid = scidvault::Database::open(
        &destination.join("database.si4"),
        scidvault::Options::default(),
        &cancel,
    )
    .unwrap();
    assert!(scid.write_profiles().is_empty());
    let scid_ids = scid
        .read(&cancel, |s| {
            assert_eq!(s.opening_count(&all, &position)?, 2);
            let p = QueryPages::page(s, &query, &page_req, q::Cancellation::default())?;
            assert_eq!(p.exact_total, Some(2));
            assert_eq!(p.ids, vec![GameId(0), GameId(1)]);
            let a = QueryPages::page(s, &all, &page_req, q::Cancellation::default())?;
            assert_eq!(a.exact_total, Some(3));
            assert_eq!(a.ids, vec![GameId(0), GameId(1), GameId(2)]);
            let mut scratch = scidvault::Scratch::default();
            for (id, ex) in a.ids.iter().zip(&expected) {
                let g = s.read_record(*id, &mut scratch)?.record.game;
                assert_eq!(&words(&g), ex);
            }
            let stats = s.opening_statistics(&all, &position)?;
            assert_eq!(
                stats
                    .continuations
                    .iter()
                    .map(|(m, v)| (m.unwrap(), v.count))
                    .collect::<BTreeMap<_, _>>(),
                BTreeMap::from([(2226u16, 1u64), (2356, 1)])
            );
            Ok(p.ids.iter().map(|i| i.0).collect::<Vec<_>>())
        })
        .unwrap();
    let mut cb = vec![];
    for name in ["classic/fixture.cbh", "modern/fixture.2cbh"] {
        let d = cbvault::bridge::Database::open(fixture.join("cbvault").join(name)).unwrap();
        assert_eq!(d.game_count().unwrap(), 1);
        let mut buf = cbvault::bridge::GameBuf::new();
        let pgn = d.game_pgn(1, &mut buf).unwrap();
        let games = parse(pgn.as_bytes(), &cancel);
        assert_eq!(games.len(), 1);
        assert_eq!(words(&games[0]), expected[0]);
        assert!(d.game_pgn(0, &mut buf).is_err());
        assert!(d.game_pgn(2, &mut buf).is_err());
        let session = cbvault::query::NativeQuerySession::new(&d).unwrap();
        let ctx = cbvault::bridge::SearchContext::new(1).unwrap();
        let (ids, _) = session
            .search_range(
                &query,
                &ctx,
                1,
                d.records(),
                None,
                q::Cancellation::default(),
            )
            .unwrap();
        assert_eq!(ids, vec![GameId(1)]);
        cb.push(json!({"format":name,"words":words(&games[0]),"pgn":pgn,"ids":[1]}));
    }
    let data = fs::read(fixture.join("plyresults/starting-list-individual.xlsx")).unwrap();
    let result = plyresults::parse_xlsx_starting_list(&data).unwrap();
    let rows = result
        .rows
        .iter()
        .map(|r| json!([r.start_no, r.name, r.rating, r.fide_id]))
        .collect::<Vec<_>>();
    assert_eq!(
        rows,
        json!([
            ["1", "Alpha, First", "2710", "100001"],
            ["2", "Beta, Second", "2520", "100002"],
            ["3", "Gamma, Unrated", "0", null]
        ])
        .as_array()
        .unwrap()
        .clone()
    );
    let err = plyresults::parse_xlsx_auto(
        &fs::read(fixture.join("plyresults/adv-truncated-zip.bin")).unwrap(),
    )
    .unwrap_err();
    assert_eq!(err.code, plyresults::ErrorCode::InvalidArchive);
    println!(
        "{}",
        json!({"status":"PASS","wire":wire,"native_pgn_resident_ids":[0,1],"scid_witness_ids":scid_ids,"scid_scope":"fresh SI4 standard mainline projection, not full rich annotation parity","cbvault":cb,"plyresults":{"rows":rows,"invalid_code":err.code.as_str()}})
    );
}
