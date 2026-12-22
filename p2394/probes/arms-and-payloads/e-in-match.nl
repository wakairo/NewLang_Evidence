sum S { A, B }
fn pick(i: usize) -> S { if (i < usize(2)) { S::A } else { S::B } }
fn main() -> unit { let g = u8(3); let r = loop (i = usize(0)) { let s = pick(i); loan_read(g) { |ref| match s { A => { continue(i + usize(1)); }, B => { break read(ref); }, } }; }; assert(r == u8(3)); unit }
