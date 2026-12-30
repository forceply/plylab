#![forbid(unsafe_code)]
use chessdb::{
    GameId, MoveNumbering,
    metadata::NumberField,
    query::{self as q, QueryPages},
    read::{Database as _, OpeningCount, OpeningStatistics, RecordRead},
    record::Cancel,
    text::TextMatch,
};
use gigachess::Board;
use serde_json::{Value, json};
use std::{collections::BTreeMap, path::Path};

fn atom(a: q::MetadataAtom) -> q::Expr<q::RecordAtom> {
    q::Expr::atom(q::RecordAtom::Metadata(a))
}

fn inspect<S: QueryPages + OpeningCount + OpeningStatistics>(s: &S) -> Value {
    let all = q::Query::new(q::Expr::True);
    let rating = atom(q::MetadataAtom::Rating {
        side: q::PlayerSide::White,
        kind: q::RatingKind::ELO,
        min: Some(2400),
        max: None,
    });
    let missing = atom(q::MetadataAtom::Missing(q::Field::Rating(
        q::PlayerSide::White,
        q::RatingKind::ELO,
    )));
    let present = atom(q::MetadataAtom::Present(q::Field::Rating(
        q::PlayerSide::White,
        q::RatingKind::ELO,
    )));
    let alpha = atom(q::MetadataAtom::Text {
        field: q::TextField::Event,
        mode: TextMatch::Exact,
        value: "Alpha".into(),
    });
    let length = |min, max| {
        atom(q::MetadataAtom::Number {
            field: NumberField::MainlinePlies,
            min,
            max,
        })
    };
    let long = length(Some(1024), None);
    let mut e4 = Board::startpos();
    let mv = gigachess::san::san_to_move(&e4, "e4").unwrap();
    e4.play(mv).unwrap();
    let mut nf3 = Board::startpos();
    let mv = gigachess::san::san_to_move(&nf3, "Nf3").unwrap();
    nf3.play(mv).unwrap();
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
    let pages = |q: &q::Query| {
        let mut ids = Vec::new();
        let mut observed_total = None;
        let mut token = None;
        for _ in 0..16 {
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
            ids.extend(p.ids.iter().map(|id| id.0 + 1));
            token = p.next;
            if token.is_none() {
                break;
            }
        }
        assert!(token.is_none());
        assert_eq!(observed_total, Some(ids.len() as u64));
        assert!(ids.windows(2).all(|v| v[0] < v[1]));
        ids
    };
    let run = |e| pages(&q::Query::new(e));
    let facts = json!({
        "all":pages(&all),
        "rating_high":run(rating.clone()),
        "rating_not_high":run(rating.clone().negate()),
        "missing_rating":run(missing.clone()),
        "present_rating":run(present),
        "rating_or_alpha":run(rating.clone().or(alpha)),
        "rating_and_e4":run(rating.clone().and(pos.clone())),
        "not_rating_and_e4":run(rating.clone().negate().and(pos.clone())),
        "missing_or_high":run(missing.clone().or(rating.clone())),
        "nonempty":run(length(Some(1),None)),
        "length0":run(length(Some(0),Some(0))),
        "length1023":run(length(Some(1023),Some(1023))),
        "length1024":run(length(Some(1024),Some(1024))),
        "length1025":run(length(Some(1025),Some(1025))),
        "long":run(long.clone()),
        "long_and_missing":run(long.clone().and(missing)),
        "not_long":run(long.clone().negate()),
        "position_e4":run(pos),
    });
    let opening = |query: &q::Query, b: &Board| {
        let target = q::ExactPosition::from_board(b);
        let count = s.opening_count(query, &target).unwrap();
        let stats = s.opening_statistics(query, &target).unwrap();
        let continuations = stats
            .continuations
            .iter()
            .map(|(m, v)| (m.unwrap(), v.count))
            .collect::<BTreeMap<_, _>>();
        json!({"count":count,"continuations":continuations})
    };
    let openings = json!({
        "e4_all":opening(&all,&e4),
        "nf3_all":opening(&all,&nf3),
        "nf3_long":opening(&q::Query::new(long),&nf3),
    });
    let req = q::PageRequest::new(2).unwrap().with_total();
    let first = QueryPages::page(s, &all, &req, q::Cancellation::default()).unwrap();
    let wrong = req.clone().after(first.next.unwrap());
    let err = QueryPages::page(
        s,
        &q::Query::new(rating),
        &wrong,
        q::Cancellation::default(),
    )
    .unwrap_err();
    assert!(
        format!("{err:?}").contains("CursorQueryMismatch"),
        "{err:?}"
    );
    let canceled = || true;
    let err = QueryPages::page(s, &all, &req, q::Cancellation(Some(&canceled))).unwrap_err();
    assert!(format!("{err:?}").contains("Cancelled"), "{err:?}");
    let invalid = q::Query::new(q::Expr::True.or(atom(q::MetadataAtom::Rating {
        side: q::PlayerSide::White,
        kind: q::RatingKind::ELO,
        min: Some(2500),
        max: Some(2200),
    })));
    let err = QueryPages::page(s, &invalid, &req, q::Cancellation::default()).unwrap_err();
    assert!(format!("{err:?}").contains("Invalid"), "{err:?}");
    json!({"facts":facts,"openings":openings,"errors":{"cursor_query_mismatch":true,"pre_cancelled":true,"invalid_hidden_leaf":true}})
}

fn read_scid(p: &Path) -> Value {
    let cancel = Cancel::default();
    let db = scidvault::Database::open(p, scidvault::Options::default(), &cancel).unwrap();
    assert!(db.write_profiles().is_empty(), "not a writer admission");
    db.read(&cancel, |session| {
        let mut result = inspect(session);
        let mut scratch = scidvault::Scratch::default();
        let mut words = Vec::new();
        for ordinal in 0..12 {
            let g = session
                .read_record(GameId(ordinal), &mut scratch)?
                .record
                .game;
            words.push(g.line.moves.iter().map(|n| n.word).collect::<Vec<_>>());
        }
        result["words"] = json!(words);
        Ok(result)
    })
    .unwrap()
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let si4 = read_scid(Path::new(&a[1]));
    let si5 = read_scid(Path::new(&a[2]));
    assert_eq!(si4, si5);
    println!("{}", json!({"si4":si4,"si5":si5}));
}
