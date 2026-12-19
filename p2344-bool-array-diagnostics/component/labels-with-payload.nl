sum Flag { true(u8), false }
fn measure(input: Flag) -> u8 {
    match input { true(v) => { v }, false => { u8(11) }, }
}
fn main() -> unit {
    let yes = measure(Flag::true(u8(42)));
    let no = measure(Flag::false);
    assert(yes == u8(42));
    assert(no == u8(11));
    unit
}
