fn f(p: ref<read,usize>, q: span<write,usize>) -> usize { let k = read(p); if (usize(0) < len(q)) { store(element(q, usize(0)), usize(99)); unit } else { unit }; k }
fn main() -> unit { unit }
