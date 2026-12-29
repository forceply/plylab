use cbvault_fixtures::{classic::{self,Builder,Tok},twocbh,TempDb};
use gigachess::Board;
use std::{fs,path::Path};
fn copy(db:&TempDb,dest:&Path){for e in fs::read_dir(db.dir()).unwrap(){let e=e.unwrap();assert!(e.file_type().unwrap().is_file());fs::copy(e.path(),dest.join(e.file_name())).unwrap();}}
fn main(){
 let dest=std::env::args().nth(1).unwrap();let dest=Path::new(&dest);
 let mut c=Builder::new();let toks=[Tok::Mv("e2e4"),Tok::Mv("e7e5"),Tok::Mv("g1f3"),Tok::Mv("b8c6"),Tok::End];
 c.game(&classic::move_record(0,None,None,&classic::encode(&Board::startpos(),&toks,0,false)));
 let db=c.write("fixture");copy(&db,&dest.join("classic"));
 let t=TempDb::create("fixture");let mut b=twocbh::Builder::new();let w=twocbh::words(&mut Board::startpos(),"e2e4 e7e5 g1f3 b8c6");let o=b.moves(1,&w);b.game(o);b.write_to(&t);copy(&t,&dest.join("modern"));
}
