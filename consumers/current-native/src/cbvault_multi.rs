#![forbid(unsafe_code)]
use cbvault::bridge::{Database, GameBuf};
use serde_json::json;
use std::{fs, path::Path};
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let root = Path::new(&a[1]);
    let output = Path::new(&a[2]);
    let mut all = vec![];
    for group in ["common", "edge"] {
        for (family, ext) in [("classic", "cbh"), ("modern", "2cbh")] {
            let path = root.join(group).join(family).join(format!("fixture.{ext}"));
            let db = Database::open(&path).unwrap();
            let mut buf = GameBuf::new();
            let mut games = vec![];
            for id in 1..=4 {
                games.push(db.game_pgn_with(id, &mut buf, true).unwrap().to_string());
            }
            fs::write(
                output.join(format!("{group}-{family}.pgn")),
                games.join("\n\n"),
            )
            .unwrap();
            assert!(db.game_pgn(0, &mut buf).is_err());
            assert!(
                db.game_pgn(if group == "common" { 5 } else { 7 }, &mut buf)
                    .is_err()
            );
            all.push(json!({"group":group,"family":family,"games":games,"records":db.records()}));
        }
    }
    let mut malformed = vec![];
    for (family, ext) in [("classic", "cbh"), ("modern", "2cbh")] {
        let src = root.join("common").join(family);
        let dest = root.join("truncated").join(family);
        fs::create_dir_all(&dest).unwrap();
        for e in fs::read_dir(src).unwrap() {
            let e = e.unwrap();
            fs::copy(e.path(), dest.join(e.file_name())).unwrap();
        }
        let moves = dest.join(if family == "classic" {
            "fixture.cbg"
        } else {
            "fixture.2cbg"
        });
        let f = fs::OpenOptions::new().write(true).open(moves).unwrap();
        f.set_len(f.metadata().unwrap().len() - 8).unwrap();
        let result = Database::open(dest.join(format!("fixture.{ext}")))
            .and_then(|db| db.game_pgn_with(4, &mut GameBuf::new(), true));
        assert!(result.is_err(), "truncated record was accepted {family}");
        malformed.push(json!({"family":family,"rejected":true}));
    }
    fs::write(output.join("malformed.json"), json!(malformed).to_string()).unwrap();
    println!("{}", json!(all));
}
