fn has_from_end(s: span<read,u8>, x: u8) -> bool {
    loop (n = len(s)) {
        if (n > usize(0)) {
            if (read(element(s, n)) == x) { return true; } else { continue(n - usize(1)); }
        } else { return false; }
    }
}

fn main() -> unit {
    let one = Array<u8,1>{u8(1)};
    let lost = loan_read(one) { |r| has_from_end(array_span(r), u8(1)) };
    unit
}
