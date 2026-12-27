fn f(a: span<write,u8>) -> unit { loop (i = usize(0), j = len(a)) { if (i < j) { let k = j - usize(1); let x = read(element(a, i)); let y = read(element(a, k)); store(element(a, i), y); store(element(a, k), x); continue(i + usize(1), k); } else { break unit; } } }
fn main() -> unit { unit }
