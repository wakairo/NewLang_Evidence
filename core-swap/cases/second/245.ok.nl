fn peel(kind: Option<u32>, ignore_missing: bool, record_missing: bool) -> u32 {
    match kind {
        None => { if (ignore_missing) { u32(0) } else { if (record_missing) { u32(0) } else { u32(2) } } },
        Some(k) => { if (k == u32(4)) { u32(1) } else { u32(3) } },
    }
}
fn main() -> unit {
    let r = peel(Option<u32>::Some(u32(1)), false, false);
    unit
}
