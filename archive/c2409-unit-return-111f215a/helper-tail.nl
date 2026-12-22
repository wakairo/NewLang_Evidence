fn f() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(block) => {
 let OneBacking { allocation, raw } = block; deallocate(allocation, raw);
 if (true) {  unit } else {  unit } }, } }
fn main() -> unit { f() }