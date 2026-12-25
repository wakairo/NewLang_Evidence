fn find(s: span<read,u8>, x: u8) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) { return true; } else { continue(i + usize(1)); }
        } else { return false; }
    }
}

fn find_or(s: Option<span<read,u8>>, x: u8, missing: bool) -> bool {
    match s {
        None => { missing },
        Some(present) => { find(present, x) },
    }
}

fn main() -> unit {
    let a = Array<u8,3>{u8(1), u8(2), u8(3)};
    let r = loan_read(a) { |b| find_or(Option<span<read,u8>>::Some(array_span(b)), u8(2), true) };
    unit
}
