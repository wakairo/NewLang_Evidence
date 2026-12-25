fn peel(k: u32) -> u32 {
    if (k == u32(4)) { u32(1) } else { u32(3) }
}
fn main() -> unit {
    let r = peel(u32(1));
    unit
}
