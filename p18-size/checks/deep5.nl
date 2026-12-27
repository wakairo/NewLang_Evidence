fn a(x: usize) -> usize { x / usize(2) }
fn b(x: usize) -> usize { let p = a(x); let q = a(p); let r = a(q); r }
fn c(x: usize) -> usize { let p = b(x); let q = b(p); let r = b(q); r }
fn d(x: usize) -> usize { let p = c(x); let q = c(p); let r = c(q); r }
fn e(x: usize) -> usize { let p = d(x); let q = d(p); let r = d(q); r }
fn f(x: usize) -> usize { let p = e(x); let q = e(p); let r = e(q); r }
fn g(x: usize) -> usize { let p = f(x); let q = f(p); let r = f(q); r }
fn main() -> unit { let z = g(usize(1000)); unit }
