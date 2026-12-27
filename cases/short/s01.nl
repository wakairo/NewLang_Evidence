fn step(x: u32) -> u32 {
    if (x < u32(100000)) { x + u32(1) } else { x }
}
fn two(x: u32) -> u32 { step(step(x)) }
fn four(x: u32) -> u32 { two(two(x)) }
fn eight(x: u32) -> u32 { four(four(x)) }
fn sixteen(x: u32) -> u32 { eight(eight(x)) }
fn thirty_two(x: u32) -> u32 { sixteen(sixteen(x)) }
fn sixty_four(x: u32) -> u32 { thirty_two(thirty_two(x)) }
fn main() -> unit {
    let a = sixty_four(u32(0));
    assert(a == u32(64));
    let b = sixty_four(sixty_four(a));
    assert(b == u32(192));
    let c = sixty_four(u32(99990));
    assert(c == u32(100000));
}
