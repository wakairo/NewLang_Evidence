export(c) fn a(x: u8) -> u8 { x }
fn main() -> unit { let h = try_heap_array<u8>(usize(3)); match h { None => { unit }, Some(b) => { unit } } }
