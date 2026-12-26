fn g(any: ref<read,i64>) -> i64 { read(any) }
fn f(any: ref<read,i64>) -> usize { loop (h = usize(0)) { let r = g(any); if (r <= i64(0)) { break h; } else { unit }; let k = usize(r); if (k < usize(5)) { continue(k); } else { break k; } } }
fn main() -> unit { let a = i64(8); let r = loan_read(a) { |x| f(x) }; unit }
