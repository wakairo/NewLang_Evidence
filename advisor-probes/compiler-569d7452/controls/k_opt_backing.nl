struct Letter { seal: u8 }
fn get() -> Option<OneBacking> { try_allocate_one<Letter>() }
fn main() -> unit { match get() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }, } }
