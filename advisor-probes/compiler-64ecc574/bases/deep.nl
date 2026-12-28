struct Out { pos: usize, bad: bool }
fn put(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { let p = read(q@pos); if (p < len(d)) { store(element(d, p), v); store(q@pos, p + usize(1)) } else { store(q@bad, true) } }
fn a3(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { put(d, q, v); put(d, q, v); put(d, q, v) }
fn b3(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { a3(d, q, v); a3(d, q, v); a3(d, q, v) }
fn c3(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { b3(d, q, v); b3(d, q, v); b3(d, q, v) }
fn e3(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { c3(d, q, v); c3(d, q, v); c3(d, q, v) }
fn f3(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { e3(d, q, v); e3(d, q, v); e3(d, q, v) }
export(c) fn go(nonnull d: span<write,u8>, v: u8) -> u8 { let o = Out { pos: usize(0), bad: false }; loan_write(o) { |q| f3(d, q, v) }; let Out { pos, bad } = o; if (pos < len(d) && !bad) { read(element(d, pos)) } else { v } }
