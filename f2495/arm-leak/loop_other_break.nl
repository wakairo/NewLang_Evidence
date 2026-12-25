fn f(a: usize, b: usize, i: usize, c: bool) -> usize {
 let v = loop (j = usize(0)) { let r = if (b >= usize(1)) { a % b } else { break usize(0); }; break r; };
 if (v <= usize(5)) { b - usize(1) } else { usize(0) }
}
fn main() -> unit { unit }
