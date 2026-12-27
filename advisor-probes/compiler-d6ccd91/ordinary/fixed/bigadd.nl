// Adds two decimal numbers given as digits 0-9, lowest first.
fn at_or_zero(s: span<read,u8>, i: usize) -> u8 { if (i < len(s)) { read(element(s, i)) } else { u8(0) } }
fn digits_ok(s: span<read,u8>) -> bool {
    loop (i = usize(0)) {
        if (i >= len(s)) { return true; } else { unit };
        if (read(element(s, i)) > u8(9)) { return false; } else { continue(i + usize(1)); }
    }
}
export(c) fn big_add(nonnull a: span<read,u8>, nonnull b: span<read,u8>, nonnull out: span<write,u8>) -> i64 {
    if (digits_ok(a) && digits_ok(b)) { unit } else { return i64(-1); };
    let n = if (len(a) > len(b)) { len(a) } else { len(b) };
    if (n > usize(1000000000)) { return i64(-1); } else { unit };
    loop (i = usize(0), carry = u8(0)) {
        if (i >= n && carry == u8(0)) { return i64(i); } else { unit };
        if (i >= len(out) || i > usize(1000000000)) { return i64(-2); } else { unit };
        let x = at_or_zero(a, i);
        let y = at_or_zero(b, i);
        if (x > u8(9) || y > u8(9) || carry > u8(1)) { return i64(-3); } else { unit };
        let t = { x + y } + carry;
        store(element(out, i), t % u8(10));
        continue(i + usize(1), t / u8(10));
    }
}
export(c) fn big_mul(nonnull a: span<read,u8>, nonnull b: span<read,u8>, nonnull out: span<write,u8>) -> bool {
    if (digits_ok(a) && digits_ok(b)) { unit } else { return false; };
    if (len(a) > len(out)) { return false; } else { unit };
    if (len(b) > { len(out) - len(a) }) { return false; } else { unit };
    loop (k = usize(0)) {
        if (k >= len(out)) { break unit; } else { unit };
        store(element(out, k), u8(0));
        continue(k + usize(1));
    };
    loop (i = usize(0)) {
        if (i >= len(a)) { return true; } else { unit };
        let x = u32(read(element(a, i)));
        let carry = loop (j = usize(0), c = u32(0)) {
            if (j >= len(b)) { break c; } else { unit };
            let y = u32(read(element(b, j)));
            let old = u32(read(element(out, i + j)));
            if (x > u32(9) || y > u32(9) || old > u32(9) || c > u32(9)) { return false; } else { unit };
            let t = { x * y } + { old + c };
            store(element(out, i + j), u8(t % u32(10)));
            continue(j + usize(1), t / u32(10));
        };
        if (carry > u32(9)) { return false; } else { unit };
        store(element(out, i + len(b)), u8(carry));
        continue(i + usize(1));
    }
}
