use cbvault_fixtures::{classic::{self,Builder,Tok},twocbh,TempDb};
use gigachess::Board;
use std::{fs,path::Path};
fn copy(db:&TempDb,dest:&Path){fs::create_dir_all(dest).unwrap();for e in fs::read_dir(db.dir()).unwrap(){let e=e.unwrap();assert!(e.file_type().unwrap().is_file());fs::copy(e.path(),dest.join(e.file_name())).unwrap();}}
fn main(){
 let dest=std::env::args().nth(1).unwrap();let dest=Path::new(&dest);
 let mut c=Builder::new();
 let toks=[Tok::Mv("e2e4"),Tok::Var,Tok::Mv("e7e5"),Tok::Mv("g1f3"),Tok::End,Tok::Mv("c7c5"),Tok::End];
 c.game(&classic::move_record(0,None,None,&classic::encode(&Board::startpos(),&toks,0,false)));
 c.annotations(&classic::annotation_items(1,&[classic::text_item(-1,false,42,"Root note"),classic::text_item(1,false,42,"Main reply"),classic::text_item(3,true,42,"Alternative before"),classic::text_item(3,false,42,"Alternative after"),classic::symbols_item(3,1,0,0)]));
 copy(&c.write("fixture"),&dest.join("classic"));
 let mut m=twocbh::Builder::new();
 let mut start=Board::startpos();let e4=twocbh::words(&mut start,"e2e4")[0];
 let mut main=start;let e5n=twocbh::words(&mut main,"e7e5 g1f3");
 let c5=twocbh::words(&mut start,"c7c5")[0];
 let off=m.moves(1,&[e4,e5n[0],0xfffd,e5n[1],0xffff,c5,0xffff]);
 let ann=m.annotations(&twocbh::annotations(&[(-1,vec![twocbh::text_annotation(false,0,"Root note")]),(1,vec![twocbh::text_annotation(false,0,"Main reply")]),(2,vec![twocbh::text_annotation(true,0,"Alternative before"),twocbh::text_annotation(false,0,"Alternative after"),twocbh::symbols_annotation(1,0,0)])]));
 m.annotated_game(off,ann);
 let mut b=cbvault_chess::start::start_board(&cbvault_chess::start::Start::Chess960(0)).unwrap();
 let w=twocbh::words_960(&mut b,0,"d2d4");
 let mut raw=vec![0xfffb,0,0xfffc];raw.extend(w);raw.push(0xffff);
 let at=m.move_frame_raw(&twocbh::framed(2,&twocbh::bytes(&raw)));m.game(at);
 let db=TempDb::create("fixture");m.write_to(&db);copy(&db,&dest.join("modern"));
 // Existing admitted independently authored fixture specifically exercises
 // revision6 quotation and following annotation; preserve all eight slots.
 for rev in [false,true]{copy(&twocbh::quotation_batch_fixture("fixture",rev),&dest.join(if rev{"revision6"}else{"revision5"}));}
}
