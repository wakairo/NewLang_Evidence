struct Kept { life: LifetimeDomain, seen: u8 }
struct P { p: ptr<Kept>, a: Allocation }
fn g(p: P) -> P { p }
fn main() -> unit { unit }
