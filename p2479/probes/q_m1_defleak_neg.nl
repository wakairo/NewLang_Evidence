struct Lease { at: ptr<u16>, own: Allocation, life: LifetimeDomain }
fn f(l: Lease) -> LifetimeDomain { let Lease { at, own, life } = l; life }
fn main() -> unit { unit }
