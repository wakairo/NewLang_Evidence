fn main() -> unit { loop (i = usize(0)) { if (i < usize(3)) { match try_allocate_one<u8>() { None => { unit }, Some(g0) => { unit }, }; continue(i + usize(1)); } else { break unit; } } }
