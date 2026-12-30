#![forbid(unsafe_code)]
use plyresults::room::{
    RoomGameIdentityScope, RoomLimits, derive_chesscom_room_core_json,
    derive_partial_chesscom_room_json_with_scope, derive_partial_chesscom_room_with_scope,
    parse_room_json,
};
use serde_json::{Value, json};
use std::fs;

fn main() {
    let path = std::env::args().nth(1).expect("fixture path");
    let fixture: Value = serde_json::from_slice(&fs::read(path).unwrap()).unwrap();
    let cases = fixture["cases"].as_array().unwrap();
    let mut output = Vec::new();
    for case in cases {
        let bytes = serde_json::to_vec(&case["room"]).unwrap();
        let limits: RoomLimits = serde_json::from_value(case["limits"].clone()).unwrap();
        let scope: RoomGameIdentityScope = serde_json::from_value(case["scope"].clone()).unwrap();
        let strict = derive_chesscom_room_core_json(&bytes, &limits);
        let partial = derive_partial_chesscom_room_json_with_scope(&bytes, &limits, scope);
        let strict_error = strict.err().map(|e| e.code.as_str());
        let typed = parse_room_json(&bytes, &limits)
            .and_then(|room| derive_partial_chesscom_room_with_scope(room, &limits, scope));
        let actual = match partial {
            Ok(p) => {
                assert_eq!(typed.unwrap(), p);
                json!({"ok":p})
            }
            Err(e) => {
                assert_eq!(typed.unwrap_err().code, e.code);
                json!({"error":e.code.as_str()})
            }
        };
        output.push(json!({"id":case["id"],"strict_error":strict_error,"partial":actual}));
    }
    println!("{}", serde_json::to_string(&output).unwrap());
}
