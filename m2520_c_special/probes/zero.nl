fn f(d: span<write,u32>) -> unit { loop (i = usize(0)) { if (i < len(d)) { store(element(d, i), u32(0)); continue(i + usize(1)); } else { return unit; } } }
fn main() -> unit { unit }
