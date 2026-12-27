fn add(a: span<read,u32>, b: span<read,u32>, out: span<write,u32>) -> bool {
    loop (i = usize(0), carry = u64(0)) {
        if (i >= len(out)) { return carry == u64(0); } else { unit };
        let x = if (i < len(a)) { u64(read(element(a, i))) } else { u64(0) };
        let y = if (i < len(b)) { u64(read(element(b, i))) } else { u64(0) };
        if (carry > u64(1)) { return false; } else { unit };
        let sum = { x + y } + carry;
        store(element(out, i), u32(sum % u64(4294967296)));
        continue(i + usize(1), sum / u64(4294967296));
    }
}
fn less(a: span<read,u32>, b: span<read,u32>) -> bool {
    if (len(a) != len(b)) { return len(a) < len(b); } else { unit };
    loop (left = len(a)) {
        if (left == usize(0) || left > len(a) || left > len(b)) { return false; } else { unit };
        let i = left - usize(1);
        let x = read(element(a, i));
        let y = read(element(b, i));
        if (x != y) { return x < y; } else { continue(i); }
    }
}
fn main() -> unit {
    let a = Array<u32,2>{u32(4294967295), u32(1)};
    let b = Array<u32,2>{u32(1), u32(0)};
    let c = Array<u32,2>{u32(0), u32(0)};
    let ok = loan_read(a) { |x| loan_read(b) { |y| loan_write(c) { |z| add(array_span(x), array_span(y), array_span(z)) } } };
    assert(ok);
    let hi = loan_read(c) { |r| read(element(array_span(r), usize(1))) };
    assert(hi == u32(2));
    let l = loan_read(a) { |x| loan_read(c) { |y| less(array_span(x), array_span(y)) } };
    assert(l);
}
