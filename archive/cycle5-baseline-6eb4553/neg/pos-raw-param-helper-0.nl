fn h() -> unit { match try_allocate_one<u8>() { None => {  unit }, Some(g0) => { let OneBacking { allocation, raw } = g0; let al0 = allocation; let rw0 = raw; deallocate(al0, rw0); unit }, } }
fn f(n: usize) -> usize { loop (i = usize(0)) { if (i < n) { h(); continue(i + usize(1)); } else { break i; } } }
fn main() -> unit { let r = f(usize(0)); assert(r == usize(0)); unit }
