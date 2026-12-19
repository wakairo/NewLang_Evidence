struct Flags { true: bool, false: bool }
fn main() -> unit { let a = Flags{true: true, false: false}; let one = a@true; let two = a@false; one; two; unit }
