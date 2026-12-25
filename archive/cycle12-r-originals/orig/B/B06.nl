fn count_spaces(s: span<read,u8>) -> usize {
    loop (i = usize(0), n = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == u8(32)) {
                if (n < len(s)) { continue(i + usize(1), n + usize(1)); } else { return n; }
            } else { continue(i + usize(1), n); }
        } else { return n; }
    }
}

fn inner_spaces(line: Option<span<read,u8>>) -> usize {
    match line {
        None => { usize(99) },
        Some(s) => {
            let end = loop (i = len(s)) {
                if (i == usize(0)) { break i; } else { };
                let at = i - usize(1);
                if (read(element(s, at)) == u8(32)) { continue(at); } else { break i; }
            };
            let kept = subspan(s, usize(0), end);
            count_spaces(kept)
        },
    }
}

fn main() -> unit {
    let none = Array<u8,0>{};
    let one = Array<u8,1>{u8(32)};
    let many = Array<u8,7>{u8(32), u8(97), u8(32), u8(98), u8(32), u8(32), u8(32)};
    let a = inner_spaces(Option<span<read,u8>>::None);
    let b = loan_read(none) { |r| let s = array_span(r); inner_spaces(Option<span<read,u8>>::Some(s)) };
    let c = loan_read(one) { |r| let s = array_span(r); inner_spaces(Option<span<read,u8>>::Some(s)) };
    let d = loan_read(many) { |r| let s = array_span(r); inner_spaces(Option<span<read,u8>>::Some(s)) };
    assert(a == usize(99));
    assert(b == usize(0));
    assert(c == usize(0));
    assert(d == usize(2));
    unit
}
