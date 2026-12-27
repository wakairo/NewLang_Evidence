// Writes a small HTTP answer into a fixed buffer.
struct Out { at: usize, full: bool }
fn put(d: span<write,u8>, o: ref<write,Out>, c: u8) -> unit {
    let at = read(o@at);
    if (at < len(d)) { store(element(d, at), c); store(o@at, at + usize(1)); } else { store(o@full, true); }
}
fn text(d: span<write,u8>, o: ref<write,Out>, s: span<read,u8>) -> unit {
    loop (i = usize(0)) {
        if (i >= len(s)) { return unit; } else { unit };
        put(d, o, read(element(s, i)));
        continue(i + usize(1));
    }
}
fn line(d: span<write,u8>, o: ref<write,Out>) -> unit { put(d, o, u8(13)); put(d, o, u8(10)); }
fn number(d: span<write,u8>, o: ref<write,Out>, v: u32) -> unit {
    let unit_of = loop (p = u32(1)) { if (v / p < u32(10) || p > u32(100000000)) { break p; } else { continue(p * u32(10)); } };
    loop (p = unit_of) {
        if (p == u32(0)) { return unit; } else { unit };
        put(d, o, u8(48) + u8(v / p % u32(10)));
        continue(p / u32(10));
    }
}
fn header(d: span<write,u8>, o: ref<write,Out>, name: span<read,u8>, v: u32) -> unit {
    text(d, o, name); put(d, o, u8(58)); put(d, o, u8(32)); number(d, o, v); line(d, o);
}
fn status(d: span<write,u8>, o: ref<write,Out>, code: u32) -> unit {
    put(d, o, u8(72)); put(d, o, u8(84)); put(d, o, u8(84)); put(d, o, u8(80)); put(d, o, u8(47));
    put(d, o, u8(49)); put(d, o, u8(46)); put(d, o, u8(49)); put(d, o, u8(32)); number(d, o, code); line(d, o);
}
export(c) fn answer(nonnull d: span<write,u8>, nonnull a: span<read,u8>, nonnull b: span<read,u8>, nonnull body: span<read,u8>, code: u32, age: u32, size: u32) -> i64 {
    let o = Out { at: usize(0), full: false };
    loan_write(o) { |w|
        status(d, w, code);
        header(d, w, a, size); header(d, w, b, age); header(d, w, a, code); header(d, w, b, size);
        line(d, w);
        text(d, w, body);
    };
    let Out { at, full } = o;
    if (full || at > usize(1000000)) { i64(-1) } else { i64(u32(at)) }
}
fn main() -> unit { unit }
