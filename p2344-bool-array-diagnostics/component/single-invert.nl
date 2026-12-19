fn True(False: bool) -> bool { if (False) { return false; } else { true } }
fn main() -> unit { let x = True(false); assert(x); unit }
