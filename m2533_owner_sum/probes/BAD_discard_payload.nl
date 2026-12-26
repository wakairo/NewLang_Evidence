fn f() -> unit { match try_heap_array<u8>(usize(4)) { None => { unit }, Some(_) => { unit }, } }
fn main() -> unit { unit }
