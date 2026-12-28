fn digit_char(d: u64) -> u8 {
    if (d < u64(10)) { u8(d) + u8(48) } else {
        if (d < u64(16)) { u8(d - u64(10)) + u8(97) } else { u8(63) }
    }
}

fn digit_count(value: u64, base: u64) -> usize {
    if (base < u64(2)) { usize(0) } else {
        loop (rest = value / base, count = usize(1)) {
            if (rest == u64(0)) { break count; } else {
                assert(count < usize(64));
                continue(rest / base, count + usize(1));
            }
        }
    }
}

fn format_u64(value: u64, base: u64, out: span<write,u8>) -> Option<usize> {
    if (base < u64(2) || base > u64(16)) { return Option<usize>::None; } else { };
    let count = digit_count(value, base);
    if (count > len(out)) { return Option<usize>::None; } else { };
    loop (left = count, rest = value) {
        if (left > usize(0) && left <= len(out)) {
            let at = left - usize(1);
            store(element(out, left), digit_char(rest % base));
            continue(at, rest / base);
        } else { break Option<usize>::Some(count); }
    }
}

fn same_text(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) == len(b)) {
        loop (i = usize(0)) {
            if (i < len(a) && i < len(b)) {
                if (read(element(a, i)) == read(element(b, i))) { continue(i + usize(1)); } else { break false; }
            } else { break true; }
        }
    } else { false }
}

fn prints_as(value: u64, base: u64, want: span<read,u8>) -> bool {
    let buffer = Array<u8,20>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    loan_write(buffer) { |w|
        let out = array_span(w);
        match format_u64(value, base, out) {
            None => { false },
            Some(n) => { if (n <= len(out)) { same_text(subspan(out, usize(0), n), want) } else { false } },
        }
    }
}

fn main() -> unit {
    let zero = Array<u8,1>{u8(48)};
    let a = loan_read(zero) { |r| prints_as(u64(0), u64(10), array_span(r)) };
    assert(a);
    let top = Array<u8,20>{
        u8(49), u8(56), u8(52), u8(52), u8(54), u8(55), u8(52), u8(52), u8(48), u8(55), u8(51), u8(55), u8(48), u8(57), u8(53), u8(53),
        u8(49), u8(54), u8(49), u8(53)
    };
    let b = loan_read(top) { |r| prints_as(u64(18446744073709551615), u64(10), array_span(r)) };
    assert(b);
    let hex = Array<u8,8>{u8(100), u8(101), u8(97), u8(100), u8(98), u8(101), u8(101), u8(102)};
    let c = loan_read(hex) { |r| prints_as(u64(3735928559), u64(16), array_span(r)) };
    assert(c);
    let binary = loan_read(hex) { |r| prints_as(u64(1048576), u64(2), array_span(r)) };
    assert(!binary);
}
