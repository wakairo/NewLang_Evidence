fn h(r: ref<read,u8>, n: usize) -> u8 { loop (i = usize(0), q = r) { if (i < n) { continue(i + usize(1), q); } else { break read(q); } } }
fn main() -> unit { let p = Array<u8, 3>{u8(1), u8(2), u8(3)}; let q = Array<u8, 3>{u8(4), u8(5), u8(6)}; loan_write(p) { |a| unit }; unit }
