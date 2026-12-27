fn narrow(x: u32) -> u8 {
    u8(x)
}
fn run() -> u8 {
    let a = narrow(u32(255));
    let b = narrow(u32(256));
    if (a < b) { a } else { b }
}
fn main() -> unit {
    let v = run();
}
