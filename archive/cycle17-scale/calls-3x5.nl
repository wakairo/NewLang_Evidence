// Short functions that call one another: five levels, three calls in each.
fn limit(x: u32) -> u32 { if (x > u32(1000)) { u32(1000) } else { if (x < u32(3)) { u32(3) } else { x } } }
fn smooth(a: u32, b: u32, c: u32) -> u32 { let x = limit(a); let y = limit(b); let z = limit(c); { { x + y } + z } / u32(3) }
fn edge(a: u32, b: u32) -> u32 { let l = smooth(a, a, b); let m = smooth(a, b, b); let r = smooth(b, l, m); if (l < m) { m - l } else { r } }
fn corner(a: u32, b: u32) -> u32 { let h = edge(a, b); let v = edge(b, a); let d = edge(h, v); if (d > h) { d } else { h } }
fn tile(a: u32) -> u32 { let p = corner(a, u32(7)); let q = corner(u32(9), a); let r = corner(p, q); if (r > u32(500)) { p } else { r } }
export(c) fn calls_run(a: u32) -> u32 { let x = tile(a); let y = tile(x); let z = tile(y); if (x == z) { y } else { z } }
