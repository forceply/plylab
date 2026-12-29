#![forbid(unsafe_code)]
use chessdb::record::{Cancel, Game, Line};
use gigachess::{
    Board, Move, Variant,
    fen::parse_fen_with_variant,
    san::{move_to_san, san_to_move},
};
use pgnvault_core::{
    CanonicalWriterConfig, NullMovePolicy, ParseOptions, PassthroughWriter, scan_partition,
};
use pgnvault_driver::{PgnInterchangeConfig, read_pgn_games_bytes, write_pgn_game};
use serde_json::{Value, json};
use std::{fs, path::Path, time::Instant};
fn parse(input: &[u8]) -> Result<Vec<Game>, String> {
    let mut games = Vec::new();
    read_pgn_games_bytes(
        input,
        &PgnInterchangeConfig::strict_canonical_interchange(),
        &Cancel::default(),
        |g| {
            games.push(g);
            Ok(())
        },
    )
    .map_err(|e| format!("{e:?}"))?;
    Ok(games)
}
fn line(l: &Line) -> Value {
    json!({"initial":l.initial_comments,"moves":l.moves.iter().map(|n| json!({"word":n.word,"before":n.annotation.before,"after":n.annotation.after,"nags":n.annotation.nags,"alternatives":n.alternatives.iter().map(line).collect::<Vec<_>>()})).collect::<Vec<_>>()})
}
fn board_value(b: &Board) -> Value {
    let wire = b.to_board96().unwrap();
    let restored = Board::from_board96(&wire).unwrap();
    assert_eq!(restored.to_fen(), b.to_fen());
    assert_eq!(restored.to_board96().unwrap(), wire);
    json!({"fen":b.to_fen(),"board96":wire.to_vec(),"check":b.in_check()})
}
fn rules(input: &Path) {
    let v: Vec<Value> = serde_json::from_slice(&fs::read(input).unwrap()).unwrap();
    let mut rows = Vec::new();
    for case in v {
        let variant = if case["chess960"].as_bool().unwrap() {
            Variant::Chess960
        } else {
            Variant::Standard
        };
        let b = parse_fen_with_variant(case["fen"].as_str().unwrap(), variant)
            .unwrap_or_else(|e| panic!("{}: {e:?}", case["id"]));
        let mut moves = vec![];
        for mv in b.legal_moves() {
            let san = move_to_san(&b, mv).unwrap().to_string();
            assert_eq!(san_to_move(&b, &san), Some(mv));
            let mut next = b;
            assert_eq!(Move::from_word(mv.word()), mv);
            next.play(mv).unwrap();
            moves.push(json!({"uci":mv.to_uci_string(),"word":mv.word(),"san":san,"next":board_value(&next)}));
        }
        moves.sort_by(|a, b| a["uci"].as_str().cmp(&b["uci"].as_str()));
        rows.push(json!({"id":case["id"],"source":board_value(&b),"moves":moves}));
    }
    println!("{}", json!(rows));
}
fn pgn(input: &Path, destination: &Path) {
    let input = fs::read(input).unwrap();
    let games = parse(&input).unwrap();
    assert!(!games.is_empty());
    let mut out = Vec::new();
    for g in &games {
        write_pgn_game(
            g,
            &mut out,
            &CanonicalWriterConfig::default(),
            NullMovePolicy::AllowAnalysis,
            &Cancel::default(),
        )
        .unwrap();
    }
    let roundtrip = parse(&out).unwrap();
    assert_eq!(games.len(), roundtrip.len());
    for (a, b) in games.iter().zip(&roundtrip) {
        assert_eq!(a.start, b.start);
        assert_eq!(a.line, b.line);
        let mut a = a.header.clone();
        a.id = b.header.id;
        assert_eq!(a, b.header);
    }
    fs::write(destination, out).unwrap();
    println!(
        "{}",
        json!(games.iter().map(|g| line(&g.line)).collect::<Vec<_>>())
    );
}
fn negative() {
    let cases = [
        (
            "duplicate-tag",
            "[Event \"a\"]\n[Event \"b\"]\n[Result \"*\"]\n\n1. e4 *",
        ),
        ("illegal-move", "[Result \"*\"]\n\n1. e5 *"),
        ("false-check", "[Result \"*\"]\n\n1. e4+ *"),
        ("wrong-indicator", "[Result \"*\"]\n\n2. e4 *"),
        ("overflow-nag", "[Result \"*\"]\n\n1. e4 $65536 *"),
        ("empty-rav", "[Result \"*\"]\n\n1. e4 () *"),
        ("missing-termination", "[Result \"*\"]\n\n1. e4"),
        ("unterminated-comment", "[Result \"*\"]\n\n1. e4 {lost"),
        (
            "null-in-check",
            "[SetUp \"1\"]\n[FEN \"4k3/8/8/8/8/8/4r3/4K3 w - - 0 1\"]\n[Result \"*\"]\n\n1. -- *",
        ),
    ];
    let mut outcomes = vec![];
    for (id, s) in cases {
        let err = parse(s.as_bytes()).expect_err(id);
        outcomes.push(json!({"id":id,"rejection":err}));
    }
    let raw=b"\xef\xbb\xbf% private-free authored escape line\r\n[Event \"A\"]\r\n[Result \"*\"]\r\n\r\n1. e4 {fake [Event \"header\"]} *\r\n\r\n\r\n[Event \"B\"]\r\n[Result \"*\"]\r\n\r\n1. d4 ;semicolon\r\nd5 *\r\n\r\n";
    let (partition, _) = scan_partition(raw, &ParseOptions::default());
    assert_eq!(partition.records.len(), 2);
    assert_eq!(
        PassthroughWriter::reconstruct_partition(raw, &partition),
        raw
    );
    println!(
        "{}",
        json!({"negative":outcomes,"passthrough_records":2,"passthrough_bytes":raw.len()})
    );
}
fn timing(input: &Path) {
    let v: Vec<Value> = serde_json::from_slice(&fs::read(input).unwrap()).unwrap();
    let boards = v
        .iter()
        .map(|case| {
            parse_fen_with_variant(
                case["fen"].as_str().unwrap(),
                if case["chess960"].as_bool().unwrap() {
                    Variant::Chess960
                } else {
                    Variant::Standard
                },
            )
            .unwrap()
        })
        .collect::<Vec<_>>();
    let produce = || {
        boards
            .iter()
            .map(|b| {
                let mut moves = b
                    .legal_moves()
                    .iter()
                    .map(|m| m.to_uci_string())
                    .collect::<Vec<_>>();
                moves.sort();
                moves
            })
            .collect::<Vec<_>>()
    };
    let want = produce();
    let mut times = vec![];
    for _ in 0..7 {
        let t = Instant::now();
        let got = std::hint::black_box(produce());
        times.push(t.elapsed().as_nanos());
        assert_eq!(got, want);
    }
    println!(
        "{}",
        json!({"workload":"warm-legal-uci-set","samples_ns":times,"moves":want})
    );
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let _start = Instant::now();
    match a.get(1).map(String::as_str) {
        Some("rules") => rules(Path::new(&a[2])),
        Some("pgn") => pgn(Path::new(&a[2]), Path::new(&a[3])),
        Some("negative") => negative(),
        Some("timing") => timing(Path::new(&a[2])),
        _ => panic!("rules INPUT | pgn INPUT OUTPUT | negative"),
    }
}
