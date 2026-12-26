struct Ct { freq: u16, len: u16 }
fn bump(bl: span<write,Ct>, at: usize, by: u16) -> unit {
    let b = bl; let nb = len(b);
    assert(at < nb);
    let e = read(element(b, at));
    let f = e@freq;
    let l = e@len;
    let sum = u32(f) + u32(by); let low = sum % u32(65536); let g = u16(low);
    store(element(b, at), Ct { freq: g, len: l })
}
fn scan_tree(tree: span<write,Ct>, bl: span<write,Ct>, max_code: usize) -> unit {
    assert(max_code < usize(573));
    let g = max_code + usize(1);
    let nt = len(tree); assert(g < nt);
    let e0 = read(element(tree, usize(0)));
    let first = e0@len;
    let eg = read(element(tree, g)); let gf = eg@freq;
    store(element(tree, g), Ct { freq: gf, len: u16(65535) });
    let zero = first == u16(0);
    loop (n = usize(0), prev = i32(-1), next = first, count = u16(0), max = if (zero) { u16(138) } else { u16(7) }, min = if (zero) { u16(3) } else { u16(4) }) {
        if (n <= max_code) {
            let cur = next;
            let en = read(element(tree, n + usize(1)));
            let nx = en@len;
            let c = count + u16(1);
            if (if (c < max) { cur == nx } else { false }) { continue(n + usize(1), prev, nx, c, max, min); } else { unit };
            if (c < min) { bump(bl, usize(cur), c) } else {
                if (cur == u16(0)) { let at = if (c <= u16(10)) { usize(17) } else { usize(18) }; bump(bl, at, u16(1)) } else {
                    let ic = i32(cur); if (ic == prev) { unit } else { bump(bl, usize(cur), u16(1)) };
                    bump(bl, usize(16), u16(1))
                }
            };
            if (nx == u16(0)) { continue(n + usize(1), i32(cur), nx, u16(0), u16(138), u16(3)); } else { unit };
            if (cur == nx) { continue(n + usize(1), i32(cur), nx, u16(0), u16(6), u16(3)); } else { unit };
            continue(n + usize(1), i32(cur), nx, u16(0), u16(7), u16(4));
        } else { return unit; }
    }
}
fn main() -> unit {
    let t = Array<Ct,8>{Ct { freq: u16(0), len: u16(2) }, Ct { freq: u16(0), len: u16(2) }, Ct { freq: u16(0), len: u16(2) }, Ct { freq: u16(0), len: u16(2) }, Ct { freq: u16(0), len: u16(2) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }};
    let b = Array<Ct,39>{Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }, Ct { freq: u16(0), len: u16(0) }};
    loan_write(t) { |x| loan_write(b) { |y| scan_tree(array_span(x), array_span(y), usize(4)) } };
    let e = loan_read(b) { |y| read(element(array_span(y), usize(2))) }; let f = e@freq; assert(f == u16(1));
    let g = loan_read(b) { |y| read(element(array_span(y), usize(16))) }; let k = g@freq; assert(k == u16(1)); unit
}
