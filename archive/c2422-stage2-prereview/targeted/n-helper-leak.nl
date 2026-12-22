fn q(r: ref<write,u8>, c: bool) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(gg) => { let OneBacking { allocation, raw } = gg; if (c) { store(r, u8(3)); return u8(1); } else { unit }; deallocate(allocation, raw); u8(2) }, } }
fn main() -> unit { let x = u8(1); let v = loan_write(x) { |p| q(p, true) }; unit }
