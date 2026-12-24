struct S { n: u32 }
struct Owned { p: ptr<S>, owner: Allocation, life: LifetimeDomain }
struct Part { headers: Owned, k: u32 }
fn main() -> unit { unit }
