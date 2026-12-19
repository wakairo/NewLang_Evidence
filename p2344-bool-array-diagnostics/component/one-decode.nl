sum Flag { true, false }
fn decode(flag: Flag) -> bool { match flag { true => { true }, false => { false } } }
fn main() -> unit { let decoded=decode(Flag::true); assert(decoded); unit }
