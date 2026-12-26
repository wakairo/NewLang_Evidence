struct Text { buf: HeapArray<u8>, used: usize }
fn put(to: span<write,u8>, at: usize, c: u8) -> unit { if (at < len(to)) { store(element(to, at), c) } else { unit } }
fn put_hex(to: span<write,u8>, at: usize, v: u32) -> unit {
    assert(at < usize(1000000));
    put(to, at, u8(48));
    put(to, at + usize(1), u8(120));
    loop (i = usize(0), rest = v) {
        if (i < usize(8)) {
            let n = u8(rest / u32(268435456));
            let where = at + usize(2);
            put(to, where + i, if (n < u8(10)) { u8(48) + n } else { u8(87) + n });
            let low = rest % u32(268435456);
            continue(i + usize(1), low * u32(16));
        } else { break unit; }
    }
}
fn table_text(to: span<write,u8>, table: span<read,u32>) -> usize {
    let k = len(table);
    loop (n = usize(0), at = usize(0)) {
        if (n < k) {
            assert(at < usize(100000));
            let q = n % usize(5);
            let first = n == usize(0);
            let line = if (first) { false } else { q == usize(0) };
            let start = if (line) {
                put(to, at, u8(32)); put(to, at + usize(1), u8(32)); put(to, at + usize(2), u8(32)); put(to, at + usize(3), u8(32));
                at + usize(4)
            } else { at };
            put_hex(to, start, read(element(table, n)));
            let end = start + usize(10);
            let left = k - n;
            if (left > usize(1)) {
                put(to, end, u8(44));
                put(to, end + usize(1), if (q == usize(4)) { u8(10) } else { u8(32) });
                continue(n + usize(1), end + usize(2));
            } else { break end; }
        } else { break at; }
    }
}
fn write_table(table: span<read,u32>) -> Option<Text> {
    let k = len(table);
    assert(k > usize(0)); assert(k <= usize(4096));
    let size = k * usize(14);
    let out = match try_heap_array<u8>(size) { None => { return Option<Text>::None; }, Some(x) => { x }, };
    let used = loan_write(out) { |w| table_text(array_span(w), table) };
    Option<Text>::Some(Text { buf: out, used: used })
}
