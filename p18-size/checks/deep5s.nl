fn a(x: usize) -> usize { x / usize(2) }
fn b(x: usize) -> usize { let p = a(x); let q = a(x); let r = a(x); r }
fn c(x: usize) -> usize { let p = b(x); let q = b(x); let r = b(x); r }
fn d(x: usize) -> usize { let p = c(x); let q = c(x); let r = c(x); r }
fn e(x: usize) -> usize { let p = d(x); let q = d(x); let r = d(x); r }
fn f(x: usize) -> usize { let p = e(x); let q = e(x); let r = e(x); r }
fn g(x: usize) -> usize { let p = f(x); let q = f(x); let r = f(x); r }
fn main() -> unit { let z = g(usize(1000)); unit }
