export(c) fn peel(kind: Option<u32>, ignore_missing: bool, record_missing: bool) -> u32 {
    match kind {
        None => { if (ignore_missing) { u32(0) } else { if (record_missing) { u32(0) } else { u32(2) } } },
        Some(k) => { if (k == u32(4)) { u32(1) } else { u32(3) } },
    }
}
