fn see(x: u8) -> u8 { x }
fn f(a: ref<read,Array<u8,6>>, p: usize, q: usize, c: bool, d: bool) -> u8 {
    let t = array_span(a);
    if (q <= usize(6)) { let n = loop (i = usize(0)) { if (c) { break usize(0); } else { unit }; assert(p < usize(6)); let y = if (d) { usize(5) - p } else { usize(5) - p }; break y; }; if (n < q) { see(read(element(t, p))) } else { u8(0) } } else { u8(0) }
}
fn main() -> unit { unit }
