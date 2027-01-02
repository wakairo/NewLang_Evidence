struct G { a: Allocation, r: Storage }
fn rel(g: G, h: G) -> unit { let G { a, r } = g; let G { a: b, r: s } = h; deallocate(a, s); deallocate(b, r) }
fn main() -> unit { unit }
