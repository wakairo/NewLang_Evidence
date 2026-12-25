export(c) fn effective_timeout(seconds: Option<u32>, fallback: u32) -> u32 {
    match seconds {
        None => { fallback },
        Some(s) => { if (s > u32(3600)) { u32(3600) } else { s } },
    }
}

export(c) fn flag_state(flag: Option<bool>) -> u8 {
    match flag {
        None => { u8(2) },
        Some(on) => { if (on) { u8(1) } else { u8(0) } },
    }
}

export(c) fn offset_or_zero(offset: Option<i64>) -> i64 {
    match offset {
        None => { i64(0) },
        Some(v) => { v },
    }
}
