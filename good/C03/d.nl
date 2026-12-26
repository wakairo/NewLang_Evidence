unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;
unchecked extern(c) fn x_sum(s: span<read,u8>) -> u32;
fn wipe(s: span<write,u8>) -> unit { x_clear(s) }
export(c) fn go(top: u8) -> u8 {
    let d = u8(5);
    let b = Array<u8,3>{u8(9), u8(9), u8(9)};
    loan_write(b) { |bw| wipe(array_span(bw)) };
    top / d
}
