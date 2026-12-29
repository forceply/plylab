#![forbid(unsafe_code)]
use chessdb::{
    GameId, MoveNumbering,
    query::{self as q, QueryPages},
    read::{
        OpeningCount, OpeningPreparationLimits, OpeningRows, OpeningStatistics,
        PreparedOpeningExplorer,
    },
    record::{Cancel, Game},
};
use gigachess::{Board, Move};
use pgnvault_driver::{PgnInterchangeConfig, read_pgn_games_bytes};
use plybyte::{NativeDatabase, NativeOptions, ProfileOptions};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    collections::BTreeMap,
    fs::{self, File},
    io::{BufWriter, Cursor, Write},
    path::Path,
    time::Instant,
};
fn parse(input: &[u8], c: &Cancel) -> Vec<Game> {
    let mut games = Vec::new();
    read_pgn_games_bytes(
        input,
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
fn digest_games(games: impl IntoIterator<Item = Game>) -> String {
    let mut h = Sha256::new();
    for mut g in games {
        g.header.id = GameId(0);
        let b = serde_json::to_vec(&g).unwrap();
        h.update((b.len() as u64).to_le_bytes());
        h.update(b);
    }
    format!("{:x}", h.finalize())
}
fn measure<T>(f: impl FnOnce() -> T) -> (T, u128) {
    let t = Instant::now();
    let o = f();
    (o, t.elapsed().as_nanos())
}
fn main() {
    let arg: Vec<String> = std::env::args().collect();
    assert_eq!(arg.len(), 4, "input.pgn db.pbyte export.pgn");
    let input = fs::read(&arg[1]).unwrap();
    let c = Cancel::default();
    let mut stage = BTreeMap::new();
    let (parsed, ns) = measure(|| parse(&input, &c));
    stage.insert("parse_owned_ns", ns);
    assert_eq!(parsed.len(), 25000);
    let ply_count: usize = parsed.iter().map(|g| g.line.moves.len()).sum();
    assert_eq!(ply_count, 1658987);
    let (input_digest, ns) = measure(|| digest_games(parsed));
    stage.insert("input_typed_digest_ns", ns);
    let (db, ns) = measure(|| {
        let d = NativeDatabase::create(
            Path::new(&arg[2]),
            ProfileOptions::COMPACT,
            NativeOptions::default(),
        )
        .unwrap();
        let r = d.import_pgn(Cursor::new(&input), 1024, &c).unwrap();
        assert_eq!(r.committed, 25000);
        d
    });
    stage.insert("compact_create_import_ns", ns);
    let (_, ns) = measure(|| {
        db.set_profile(db.snapshot_id().unwrap(), ProfileOptions::BALANCED, &c)
            .unwrap()
    });
    stage.insert("balanced_build_ns", ns);
    let (_, ns) = measure(|| db.close());
    stage.insert("close_ns", ns);
    let (db, ns) = measure(|| {
        NativeDatabase::open_read_only(Path::new(&arg[2]), NativeOptions::default()).unwrap()
    });
    stage.insert("reopen_ns", ns);
    let mut b = Board::startpos();
    b.play(Move::from_word(1804)).unwrap();
    let target = q::ExactPosition::from_board(&b);
    let all = q::Query::new(q::Expr::True);
    let position = q::Query::new(q::Expr::atom(q::RecordAtom::Exists(
        q::PositionSearch::new(
            q::Expr::atom(q::BoardAtom::Exact(q::ExactPosition::from_board(&b))),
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
    )));
    let req = q::PageRequest::new(25).unwrap().with_total();
    let (query, ns) = measure(|| {
        db.read(&c,|s|{let a=QueryPages::page(s,&all,&req,q::Cancellation::default())?;let p=QueryPages::page(s,&position,&req,q::Cancellation::default())?;assert_eq!(a.exact_total,Some(25000));Ok(json!({"all":[a.exact_total,a.ids.iter().map(|i|i.0).collect::<Vec<_>>()],"position":[p.exact_total,p.ids.iter().map(|i|i.0).collect::<Vec<_>>()] }))}).unwrap()
    });
    stage.insert("first_pages_ns", ns);
    let mut samples: Vec<Value> = vec![];
    let result=db.read(&c,|s|{
  let (count,cn)=measure(||s.opening_count(&all,&target).unwrap());
  let (stats,sn)=measure(||s.opening_statistics(&all,&target).unwrap());
  let (rows,rn)=measure(||s.opening_rows(&all,&target,&req).unwrap());
  stage.insert("opening_count_ns",cn);stage.insert("opening_stats_ns",sn);stage.insert("opening_rows_ns",rn);
  let (p,pn)=measure(||s.prepare_opening(&all,&target,OpeningPreparationLimits::default()).unwrap());stage.insert("opening_prepare_ns",pn);
  for _ in 0..15{
   let(a,an)=measure(||QueryPages::page(s,&all,&req,q::Cancellation::default()).unwrap());
   let(e,en)=measure(||QueryPages::page(s,&position,&req,q::Cancellation::default()).unwrap());
   let(c,cn)=measure(||s.prepared_opening_count(&p).unwrap());assert_eq!(c,count);
   let(st,sn)=measure(||s.prepared_opening_statistics(&p).unwrap());assert_eq!(st.continuations,stats.continuations);
   assert_eq!(a.exact_total,Some(25000));assert_eq!(Some(count),e.exact_total);
   samples.push(json!({"all_ns":an,"position_ns":en,"prepared_count_ns":cn,"prepared_stats_ns":sn}));
  }
  Ok(json!({"opening_count":count,"opening_continuations":stats.continuations.iter().map(|(m,v)|(m.map(|x|x.to_string()).unwrap_or("terminal".into()),v.count)).collect::<BTreeMap<_,_>>(),"opening_ids":rows.page.ids.iter().map(|i|i.0).collect::<Vec<_>>() }))
 }).unwrap();
    let (owned_hash, ns) = measure(|| {
        db.read(&c, |s| {
            let mut records = Vec::with_capacity(25000);
            for id in 1..=25000 {
                records.push(s.record(GameId(id))?.game);
            }
            Ok(digest_games(records))
        })
        .unwrap()
    });
    stage.insert("owned_read_digest_ns", ns);
    assert_eq!(
        owned_hash, input_digest,
        "full input to stored typed semantic digest changed"
    );
    let (_, ns) = measure(|| {
        let mut writer = BufWriter::new(File::create(&arg[3]).unwrap());
        db.read(&c, |s| s.export_pgn(&mut writer)).unwrap();
        writer.flush().unwrap();
    });
    stage.insert("export_write_flush_ns", ns);
    let (_, ns) = measure(|| File::open(&arg[3]).unwrap().sync_all().unwrap());
    stage.insert("export_fsync_ns", ns);
    db.close();
    let output = fs::read(&arg[3]).unwrap();
    let (round_hash, ns) = measure(|| digest_games(parse(&output, &c)));
    stage.insert("roundtrip_typed_digest_ns", ns);
    assert_eq!(round_hash, owned_hash);
    println!(
        "{}",
        json!({"schema_version":1,"cohort":env!("CARGO_PKG_NAME"),"games":25000,"plies":ply_count,"input_sha256":format!("{:x}",Sha256::digest(input)),"export_sha256":format!("{:x}",Sha256::digest(&output)),"typed_game_sha256":owned_hash,"input_bytes":fs::metadata(&arg[1]).unwrap().len(),"export_bytes":output.len(),"stored_bytes":fs::metadata(&arg[2]).unwrap().len(),"stage_ns":stage,"query":query,"opening":result,"samples":samples})
    );
}
