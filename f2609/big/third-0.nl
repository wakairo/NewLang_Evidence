fn larger(a: usize, b: usize) -> usize { if (a > b) { return a; } else { unit }; return b; }
fn step(n: usize) -> usize { if (n > usize(100)) { return usize(1); } else { unit }; return usize(2); }
fn steps8(n: usize) -> usize { let a = step(n); let b = step(n); let c = step(n); let d = step(n); let e = step(n); let f = step(n); let g = step(n); let h = step(n); return h; }
fn steps64(n: usize) -> usize { let a = steps8(n); let b = steps8(n); let c = steps8(n); let d = steps8(n); let e = steps8(n); let f = steps8(n); let g = steps8(n); let h = steps8(n); return h; }
fn steps512(n: usize) -> usize { let a = steps64(n); let b = steps64(n); let c = steps64(n); let d = steps64(n); let e = steps64(n); let f = steps64(n); let g = steps64(n); let h = steps64(n); return h; }
export(c) fn probe(n: usize) -> usize { let a = steps512(n); let b = steps512(n); let c = steps512(n); let d = steps512(n); let e = steps512(n); return larger(larger(step(n), a), larger(step(n), b)); }
fn main() -> unit { unit }
