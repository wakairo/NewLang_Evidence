fn f(d: span<write,u32>, s: span<read,u32>) -> unit { loop (i = usize(0)) { if (i < len(d)) { if (i < len(s)) { store(element(d, i), read(element(s, i))); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
fn main() -> unit { unit }
