fn digit_char(d: u32) -> u8 {
    if (d < u32(10)) {
        u8(48) + u8(d)
    } else {
        if (d < u32(16)) { u8(87) + u8(d) } else { u8(63) }
    }
}

fn count_digits(value: u32, base: u32) -> usize {
    if (base < u32(2)) {
        return usize(0);
    } else { };
    loop (rest = value / base, digits = usize(1)) {
        if (rest == u32(0)) {
            break digits;
        } else {
            continue(rest / base, digits + usize(1));
        }
    }
}

fn write_number(out: span<write,u8>, value: u32, base: u32) -> usize {
    let digits = count_digits(value, base);
    if (base >= u32(2) && digits <= len(out)) {
        loop (left = digits, rest = value) {
            if (left > usize(0)) {
                store(element(out, left - usize(1)), digit_char(rest % base));
                continue(left - usize(1), rest / base);
            } else {
                break digits;
            }
        }
    } else {
        usize(0)
    }
}

fn same(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) != len(b)) {
        return false;
    } else { };
    loop (i = usize(0)) {
        if (i < len(a)) {
            if (read(element(a, i)) != read(element(b, i))) { return false; } else { };
            continue(i + usize(1));
        } else {
            return true;
        }
    }
}

fn prints_as(value: u32, base: u32, want: span<read,u8>) -> bool {
    let buffer = Array<u8,10>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let used = loan_write(buffer) { |w| write_number(array_span(w), value, base) };
    loan_read(buffer) { |r|
        let all = array_span(r);
        if (used <= len(all)) { same(subspan(all, usize(0), used), want) } else { false }
    }
}

fn main() -> unit {
    let largest = Array<u8,10>{u8(52), u8(50), u8(57), u8(52), u8(57), u8(54), u8(55), u8(50), u8(57), u8(53)};
    let zero = Array<u8,1>{u8(48)};
    let coffee = Array<u8,6>{u8(99), u8(48), u8(102), u8(102), u8(101), u8(101)};
    let a = loan_read(largest) { |r| prints_as(u32(4294967295), u32(10), array_span(r)) };
    let b = loan_read(zero) { |r| prints_as(u32(0), u32(10), array_span(r)) };
    let c = loan_read(coffee) { |r| prints_as(u32(12648430), u32(16), array_span(r)) };
    assert(a);
    assert(b);
    assert(c);
    let narrow = Array<u8,3>{u8(0), u8(0), u8(0)};
    let used = loan_write(narrow) { |w| write_number(array_span(w), u32(1000), u32(10)) };
    assert(used == usize(0));
}
