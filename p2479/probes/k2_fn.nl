struct Kept { life: LifetimeDomain, seen: u8 }
fn close(k: Kept) -> u8 { let Kept { life, seen } = k; finalize_domain(life); seen }
fn pass(k: Kept) -> Kept { k }
fn make(n: u8) -> Kept { let life = lifetime_domain(); Kept { life: life, seen: n } }
fn main() -> unit {
    let k = pass(make(u8(5)));
    let s = close(k);
    assert(s == u8(5));
}
