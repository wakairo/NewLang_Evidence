struct H { a: Array<u8,4>, k: u8 }
fn f(a: ref<write,Array<u8,4>>) -> unit { loop (i = usize(0)) { if (i < usize(4)) { store(element(array_span(a), i), u8(9)); continue(i + usize(1)); } else { break unit; } } }
fn main() -> unit { let h = H { a: Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}, k: u8(5) }; loan_write(h@a) { |p| f(p) }; let z = h@a; let g = loan_read(z) { |r| read(element(array_span(r), usize(3))) }; assert(g == u8(9)); assert(h@k == u8(5)); unit }
