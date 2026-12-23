fn s(a: ref<write, Array<u8, 3>>, i: usize) -> unit { let t = array_span(a); if (i < usize(1)) { unit } else { if (i < usize(1)) { if (i < usize(3)) { store(element(t, i), u8(1)); unit } else { unit }; unit } else { unit }; unit }; unit }
fn f(n: usize) -> unit { let p = Array<u8, 3>{u8(5), u8(0), u8(0)}; loan_write(p) { |a| s(a, n) }; unit }
fn main() -> unit { unit }
