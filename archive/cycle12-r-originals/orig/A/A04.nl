export(c) fn comma_count(cstr line: Option<span<read,u8>>) -> usize {
    match line {
        None => { usize(0) },
        Some(s) => {
            loop (i = usize(0), commas = usize(0)) {
                if (i < len(s)) {
                    if (read(element(s, i)) == u8(44)) {
                        if (commas < len(s)) {
                            continue(i + usize(1), commas + usize(1));
                        } else { return commas; }
                    } else { continue(i + usize(1), commas); }
                } else { return commas; }
            }
        },
    }
}

export(c) fn name_length(nonnull cstr name: span<read,u8>) -> usize {
    len(name)
}

export(c) fn last_char(nonnull cstr name: span<read,u8>) -> u8 {
    let n = len(name);
    if (n > usize(0)) { read(element(name, n - usize(1))) } else { u8(0) }
}
