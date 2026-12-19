sum Flag { true, false }
fn decode(flag: Flag) -> bool { match flag { true => { u8(0) < u8(1) }, false => { u8(1) < u8(0) } } }
fn main() -> unit { let decoded=decode(Flag::true); assert(decoded); unit }
