struct OneBacking { v: u8 }
fn f(g: OneBacking) -> OneBacking { g }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(p) => { let OneBacking { allocation, raw } = p; deallocate(allocation, raw) }, } }
