sum Flag { true, false }
fn decode(flag: Flag) -> bool { match flag { true => { true }, false => { true } } }
fn main() -> unit { let decoded=decode(Flag::true); assert(decoded); unit }
