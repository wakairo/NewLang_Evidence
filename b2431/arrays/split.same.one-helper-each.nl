fn h1(a: ref<write,Array<u8,2>>) -> unit { loop (i = usize(0)) { if (i < usize(2)) { let old = replace(element(array_span(a), i), u8(9)); continue(i + usize(1)); } else { break unit; } } }
fn h2(b: ref<write,Array<u8,2>>) -> unit { loop (i = usize(0)) { if (i < usize(2)) { let old = replace(element(array_span(b), i), u8(9)); continue(i + usize(1)); } else { break unit; } } }
fn h(a: ref<write,Array<u8,2>>, b: ref<write,Array<u8,2>>) -> unit { h1(a); h2(b); unit }
fn main() -> unit { let x = Array<u8,2>{u8(1),u8(2)}; let y = Array<u8,2>{u8(1),u8(2)}; loan_write(x) { |p| loan_write(y) { |q| h(p, q) } }; let ex = loan_read(x) { |q| read(element(array_span(q), usize(1))) }; assert(ex == u8(9)); let ey = loan_read(y) { |q| read(element(array_span(q), usize(1))) }; assert(ey == u8(9)); unit }
