unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;
unchecked extern(c) fn x_sum(s: span<read,u8>) -> u32;
export(c) fn go(top: u8) -> u8 {
    let a = Array<u8,2>{u8(1), u8(1)};
    loan_write(a) { |aw|
        let s = array_span(aw);
        store(element(s, usize(0)), u8(5));
        x_sum(s);
        top / read(element(s, usize(0)))
    }
}
