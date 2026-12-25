fn final(s: span<read,u8>) -> u8 {
    if (len(s) > usize(0)) {
        let k = len(s) - usize(1);
        if (k < len(s)) { read(element(s, k)) } else { u8(0) }
    } else { u8(0) }
}

fn main() -> unit {
    let none = Array<u8,0>{};
    let lost = loan_read(none) { |r| final(array_span(r)) };
    unit
}
