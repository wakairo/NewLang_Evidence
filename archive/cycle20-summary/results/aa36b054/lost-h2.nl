fn h2(s: span<write,u8>, a: usize) -> usize {
    let c4 = loop (j5 = usize(0), nj5 = usize(0)) { if (j5 >= len(s)) { break nj5; } else { unit }; let mj5 = if (read(element(s, j5)) == u8(3)) { nj5 + usize(1) } else { nj5 }; continue(j5 + usize(1), mj5); };
    let w6 = c4;
    if (w6 == usize(0)) { return usize(1); } else { unit };
    let h7 = len(s) / w6;
    if (a >= w6 || c4 >= h7) { return usize(2); } else { unit };
    let x8 = c4 * w6 + a;
    store(element(s, x8), u8(2));
    x8
}
fn main() -> unit { unit }
