struct Field { start: usize, size: usize }
fn field_end(s: span<read,u8>, from: usize) -> usize {
    loop (i = from) {
        if (i >= len(s)) { return i; } else { unit };
        let c = read(element(s, i));
        if (c == u8(44) || c == u8(10)) { return i; } else { continue(i + usize(1)); }
    }
}
fn split(s: span<read,u8>, out: span<write,Field>) -> usize {
    loop (at = usize(0), n = usize(0)) {
        if (n >= len(out) || at > len(s)) { return n; } else { unit };
        let end = field_end(s, at);
        if (end < at) { return n; } else { unit };
        store(element(out, n), Field { start: at, size: end - at });
        if (end >= len(s)) { return n + usize(1); } else { unit };
        continue(end + usize(1), n + usize(1));
    }
}
fn parse(s: span<read,u8>) -> Option<i32> {
    if (len(s) == usize(0)) { return Option<i32>::None; } else { unit };
    let minus = read(element(s, usize(0))) == u8(45);
    loop (i = if (minus) { usize(1) } else { usize(0) }, v = i32(0)) {
        if (i >= len(s)) {
            return Option<i32>::Some(if (minus) { i32(0) - v } else { v });
        } else { unit };
        let c = read(element(s, i));
        if (c < u8(48) || c > u8(57)) { return Option<i32>::None; } else { unit };
        let d = i32(c - u8(48));
        if (v > { { i32(2147483647) - d } / i32(10) }) { return Option<i32>::None; } else { unit };
        continue(i + usize(1), { v * i32(10) } + d);
    }
}
fn sum(s: span<read,u8>, fields: span<read,Field>, n: usize) -> i64 {
    loop (i = usize(0), total = i64(0)) {
        if (i >= n || i >= len(fields)) { return total; } else { unit };
        let f = read(element(fields, i));
        if (f@start > len(s) || f@size > { len(s) - f@start }) { return total; } else { unit };
        let v = match parse(subspan(s, f@start, f@size)) { None => { i32(0) }, Some(x) => { x } };
        if (total > i64(1000000000000) || total < i64(-1000000000000)) { return total; } else { unit };
        continue(i + usize(1), total + i64(v));
    }
}
fn main() -> unit {
    let t = Array<u8,7>{u8(49), u8(50), u8(44), u8(45), u8(53), u8(44), u8(51)};
    let zero = Field { start: usize(0), size: usize(0) };
    let f = Array<Field,4>{zero, zero, zero, zero};
    let count = loan_read(t) { |r| loan_write(f) { |w| split(array_span(r), array_span(w)) } };
    assert(count == usize(3));
    let total = loan_read(t) { |r| loan_read(f) { |g| sum(array_span(r), array_span(g), count) } };
    assert(total == i64(10));
}
