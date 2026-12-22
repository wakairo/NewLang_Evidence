fn run(a: u8) -> u8 { match try_allocate_one<u8>() { None => { u8(255) }, Some(g) => {
  let OneBacking { allocation, raw } = g; deallocate(allocation, raw); if (a < u8(10)) { deallocate(allocation, raw); return u8(1); } else { unit }; u8(0) }, } }
fn main() -> unit { let x = run(u8(5)); unit }
