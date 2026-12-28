struct Set { bits: u32 }

fn has(s: Set, i: usize) -> bool {
    if (i < usize(32)) { { s@bits >> i } % u32(2) == u32(1) } else { false }
}

fn with(s: Set, i: usize) -> Set {
    if (i >= usize(32) || has(s, i)) { return s; } else { };
    let bit = u32(1) << i;
    let bits = s@bits;
    assert(bits <= u32(4294967295) - bit);
    Set { bits: bits + bit }
}

fn size(s: Set) -> u32 {
    loop (rest = s@bits, count = u32(0)) {
        if (rest == u32(0)) { break count; } else {
            assert(count < u32(32));
            continue(rest / u32(2), count + rest % u32(2));
        }
    }
}

fn common(a: Set, b: Set) -> Set {
    loop (i = usize(0), out = Set { bits: u32(0) }) {
        if (i < usize(32)) {
            if (has(a, i) && has(b, i)) { continue(i + usize(1), with(out, i)); } else { continue(i + usize(1), out); }
        } else { break out; }
    }
}

fn from_members(members: span<read,u8>) -> Set {
    loop (i = usize(0), out = Set { bits: u32(0) }) {
        if (i < len(members)) {
            continue(i + usize(1), with(out, usize(read(element(members, i)))));
        } else { break out; }
    }
}

fn main() -> unit {
    let evens = Array<u8,5>{u8(0), u8(2), u8(4), u8(31), u8(2)};
    let others = Array<u8,4>{u8(2), u8(3), u8(31), u8(40)};
    let a = loan_read(evens) { |r| from_members(array_span(r)) };
    let b = loan_read(others) { |r| from_members(array_span(r)) };
    assert(a@bits == u32(2147483669));
    let both = common(a, b);
    let count = size(both);
    assert(count == u32(2));
    let two = has(both, usize(2));
    let four = has(both, usize(4));
    assert(two && !four);
}
