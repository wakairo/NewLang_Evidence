sum Flag { true, false }
fn decode(flag: Flag) -> bool { match flag { true => { true }, false => { false } } }
fn main() -> unit { let x=decode(Flag::true); let y=decode(Flag::false); x; y; unit }
