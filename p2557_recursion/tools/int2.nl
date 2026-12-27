struct S { x: usize, y: usize }
fn f1(p0: span<read,S>) -> usize { if (len(p0) < usize(2)) { return usize(0); } else { unit }; let e00 = element(p0, usize(0)); let l8 = loop (i8 = usize(0)) { if (i8 < usize(2)) { continue(i8 + usize(1)); } else { break i8; } }; l8 }
fn main() -> unit { let x = Array<S,2>{S{x:usize(0),y:usize(0)},S{x:usize(0),y:usize(1)}}; loan_write(x) { |p9| let p3 = array_span(p9); f1(p3) }; unit }
