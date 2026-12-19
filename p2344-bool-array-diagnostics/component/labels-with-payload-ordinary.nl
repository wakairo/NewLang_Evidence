sum Flag { yes(u8), no }
fn measure(input: Flag) -> u8 {
    match input { yes(v) => { v }, no => { u8(11) }, }
}
fn main() -> unit {
    let yes = measure(Flag::yes(u8(42)));
    let no = measure(Flag::no);
    assert(yes == u8(42));
    assert(no == u8(11));
    unit
}
