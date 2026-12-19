sum Flag { Yes, No }
fn decode(flag: Flag) -> bool { match flag { Yes => { u8(0) < u8(1) }, No => { u8(1) < u8(0) } } }
fn main() -> unit { let decoded=decode(Flag::Yes); assert(decoded); unit }
