struct OneBacking { v: u8 }
fn f(g: OneBacking) -> OneBacking { g }
fn main() -> unit { let g = f(OneBacking { v: u8(3) }); assert(g@v == u8(3)) }
