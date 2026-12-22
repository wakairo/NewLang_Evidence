sum S { A, B }
fn f(s: S, c: bool) -> unit { match s { A => { unit }, B => { if (c) { return unit; } else { unit } }, } }
fn main() -> unit { f(S::A, true); f(S::B, true) }