// D, no cursor: each function gets the text it looks at and says how much it took.
fn blanks(s: span<read,u8>) -> usize { loop (n = usize(0)) { if (n >= len(s)) { return n; } else { unit }; if (read(element(s, n)) == u8(32)) { continue(n + usize(1)); } else { return n; } } }
fn digits(s: span<read,u8>) -> usize { loop (n = usize(0)) { if (n >= len(s)) { return n; } else { unit }; let c = read(element(s, n)); if (c >= u8(48) && c <= u8(57)) { continue(n + usize(1)); } else { return n; } } }
// s is digits and nothing else.
fn value(s: span<read,u8>) -> Option<u32> {
    loop (i = usize(0), v = u32(0)) {
        if (i >= len(s)) { return Option<u32>::Some(v); } else { unit };
        let c = read(element(s, i));
        if (c < u8(48) || c > u8(57) || v > u32(1000000)) { return Option<u32>::None; } else { unit };
        continue(i + usize(1), { v * u32(10) } + u32(c - u8(48)));
    }
}
export(c) fn sum_d(nonnull b: span<read,u8>) -> i64 {
    loop (at = usize(0), total = i64(0)) {
        if (at >= len(b)) { return i64(-1); } else { unit };
        let rest = subspan(b, at, len(b) - at);
        let k = blanks(rest);
        if (k >= len(rest)) { return i64(-1); } else { unit };
        let num = subspan(rest, k, len(rest) - k);
        let n = digits(num);
        if (n == usize(0) || n > len(num)) { return i64(-1); } else { unit };
        let v = match value(subspan(num, usize(0), n)) { None => { return i64(-1); }, Some(v) => { v }, };
        if (total > i64(1000000000000)) { return i64(-1); } else { unit };
        let more = total + i64(v);
        let after = subspan(num, n, len(num) - n);
        let g = blanks(after);
        if (g >= len(after)) { return more; } else { unit };
        if (read(element(after, g)) != u8(44)) { return i64(-1); } else { unit };
        continue({ { { at + k } + n } + g } + usize(1), more);
    }
}
