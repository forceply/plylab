use cbvault_fixtures::{classic::{self,Builder,Tok},twocbh,TempDb};
use gigachess::Board;
use std::{fs,path::Path};
fn copy(db:&TempDb,dest:&Path){fs::create_dir_all(dest).unwrap();for e in fs::read_dir(db.dir()).unwrap(){let e=e.unwrap();assert!(e.file_type().unwrap().is_file());fs::copy(e.path(),dest.join(e.file_name())).unwrap();}}
const GAMES:[&str;4]=["e2e4 e7e5 g1f3 b8c6","d2d4 d7d5 c2c4 e7e6","c2c4 e7e5 b1c3 g8f6","g1f3 d7d5 d2d4 g8f6"];
fn main(){
 let dest=std::env::args().nth(1).unwrap();let dest=Path::new(&dest);
 for edge in [false,true] {
  let group=if edge {"edge"} else {"common"};
  let mut c=Builder::new();
  let mut m=twocbh::Builder::new();
  let white=m.player("Morphy","");let black=m.player("Anderssen","");let event=m.tournament("Paris","",0);
  for (i,moves) in GAMES.iter().enumerate() {
    let mut toks=moves.split_whitespace().map(Tok::Mv).collect::<Vec<_>>();toks.push(Tok::End);
    c.game(&classic::move_record(0,None,None,&classic::encode(&Board::startpos(),&toks,0,false)));
    let comment=format!("Authored comment {}",i+1);
    c.annotations(&classic::annotation_items((i+1) as u32,&[classic::text_item(0,false,42,&comment),classic::symbols_item(0,1,0,0)]));
    let w=twocbh::words(&mut Board::startpos(),moves);let off=m.moves(1,&w);
    let ann=m.annotations(&twocbh::annotations(&[(0,vec![twocbh::text_annotation(false,0,&comment),twocbh::symbols_annotation(1,0,0)])]));
    twocbh::set_entities(m.annotated_game(off,ann),white,black,event);
  }
  if edge {
    let t=[Tok::Mv("e2e4"),Tok::End];
    c.game(&classic::move_record(0,None,None,&classic::encode(&Board::startpos(),&t,0,false)))[0]|=0x80;
    c.text(&[(42,b"Authored guide")]);
    let w=twocbh::words(&mut Board::startpos(),"e2e4");let off=m.moves(1,&w);
    m.deleted_game(off);
    let tag=m.tag("Authored guide");m.text(tag,white,0);
  }
  let db=c.write("fixture");copy(&db,&dest.join(group).join("classic"));
  let db=TempDb::create("fixture");m.write_to(&db);copy(&db,&dest.join(group).join("modern"));
 }
}
