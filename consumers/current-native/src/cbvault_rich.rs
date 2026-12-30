#![forbid(unsafe_code)]
use cbvault::bridge::{Database, GameBuf};
use serde_json::json;
use std::{fs, path::Path};
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let root = Path::new(&a[1]);
    let out = Path::new(&a[2]);
    let mut result = vec![];
    for (name, ext, count) in [
        ("classic", "cbh", 1),
        ("modern", "2cbh", 2),
        ("revision5", "2cbh", 8),
        ("revision6", "2cbh", 8),
    ] {
        let db = Database::open(root.join(name).join(format!("fixture.{ext}"))).unwrap();
        assert_eq!(db.records(), count);
        let mut b = GameBuf::new();
        let mut games = vec![];
        for i in 1..=count {
            games.push(db.game_pgn_with(i, &mut b, true).unwrap());
        }
        fs::write(out.join(format!("{name}.pgn")), games.join("\n\n")).unwrap();
        result.push(json!({"name":name,"ext":ext,"games":games}));
    }
    println!("{}", json!(result));
}
