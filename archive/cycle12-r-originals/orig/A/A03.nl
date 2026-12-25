export(c) fn first_or(items: Option<span<read,u32>>, missing: u32, empty: u32) -> u32 {
    match items {
        None => { missing },
        Some(s) => {
            if (usize(0) < len(s)) { read(element(s, usize(0))) } else { empty }
        },
    }
}

export(c) fn clear_all(items: Option<span<write,u32>>) -> u8 {
    match items {
        None => { u8(0) },
        Some(s) => {
            loop (i = usize(0)) {
                if (i < len(s)) {
                    store(element(s, i), u32(0));
                    continue(i + usize(1));
                } else { break unit; }
            };
            if (len(s) == usize(0)) { u8(1) } else { u8(2) }
        },
    }
}
