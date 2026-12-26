sum Slot { Free, Used(u32), }
fn add(slot: Slot, n: u32) -> Slot {
    match slot {
        Free => { Slot::Free },
        Used(v) => { if (v < u32(1000) && n < u32(1000)) { Slot::Used(v + n) } else { Slot::Used(v) } },
    }
}
fn main() -> unit { let s = Slot::Used(u32(3)); let t = add(s, u32(4)); unit }
