fn digit(v: u8) -> u8 {
    if (v < u8(26)) { return u8(65) + v; } else { unit };
    if (v < u8(52)) { return u8(71) + v; } else { unit };
    if (v < u8(62)) { return v - u8(4); } else { unit };
    if (v == u8(62)) { u8(43) } else { u8(47) }
}
fn put4(out: span<write,u8>, a: u8, b: u8, c: u8) -> bool {
    if (len(out) < usize(4)) { return false; } else { unit };
    let x = a / u8(4);
    let y = { a % u8(4) } * u8(16);
    let y2 = y + { b / u8(16) };
    let z = { b % u8(16) } * u8(4);
    let z2 = z + { c / u8(64) };
    let w = c % u8(64);
    store(element(out, usize(0)), digit(x));
    store(element(out, usize(1)), digit(y2));
    store(element(out, usize(2)), digit(z2));
    store(element(out, usize(3)), digit(w));
    true
}
export(c) fn b64(nonnull s: span<read,u8>, nonnull out: span<write,u8>) -> i64 {
    loop (i = usize(0), o = usize(0)) {
        if (o > len(out) || o > usize(1000000)) { return i64(-1); } else { unit };
        if (i >= len(s)) { return i64(o); } else { unit };
        let left = len(s) - i;
        let a = read(element(s, i));
        let b = if (left > usize(1)) { read(element(s, i + usize(1))) } else { u8(0) };
        let c = if (left > usize(2)) { read(element(s, i + usize(2))) } else { u8(0) };
        let room = subspan(out, o, len(out) - o);
        if (put4(room, a, b, c)) { unit } else { return i64(-1); };
        if (left < usize(3)) {
            if (len(room) < usize(4)) { return i64(-1); } else { unit };
            store(element(room, usize(3)), u8(61));
            if (left == usize(1)) { store(element(room, usize(2)), u8(61)); } else { unit };
            return i64(o) + i64(4);
        } else { unit };
        continue(i + usize(3), o + usize(4));
    }
}
