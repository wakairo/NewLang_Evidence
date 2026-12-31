fn at(input: span<read,u8>, start: usize, step: usize) -> u8 {
    if (start < usize(16) && step < usize(16)) {
        let position = { start + step } % usize(16);
        if (position < len(input)) { read(element(input, position)) } else { u8(0) }
    } else { u8(0) }
}

export(c) fn select_bytes(nonnull input: span<read,u8>, nonnull output: span<write,u8>,
                          start_value: u8, count_value: u8, cutoff: u8, capacity_value: u8) -> i32 {
    let start = usize(start_value);
    let count = usize(count_value);
    let capacity = usize(capacity_value);
    if (len(input) != usize(16) || len(output) != usize(16) ||
        capacity > usize(16) || start >= usize(16) || count > usize(16)) {
        return i32(0) - i32(1);
    } else { unit };
    let seen = Array<u8,256>{
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)
    };
    let filtered = Array<u8,16>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    loan_write(seen) { |seen_ref|
        loan_write(filtered) { |filtered_ref|
            let used = array_span(seen_ref);
            let scratch = array_span(filtered_ref);
            let total = loop (step = usize(0), hits = usize(0)) {
                if (step >= count || step >= usize(16)) { break hits; } else { unit };
                let value = at(input, start, step);
                let key = usize(value);
                let next = if (value >= cutoff && key < len(used) &&
                               read(element(used, key)) == u8(0) &&
                               hits < len(scratch) && hits < usize(16)) {
                    store(element(used, key), u8(1));
                    store(element(scratch, hits), value);
                    hits + usize(1)
                } else { hits };
                continue(step + usize(1), next);
            };
            if (total > capacity || total > usize(16)) { i32(0) - i32(2) } else {
                loop (index = usize(0)) {
                    if (index >= total || index >= usize(16) || index >= len(output) ||
                        index >= len(scratch)) { break unit; } else { unit };
                    store(element(output, index), read(element(scratch, index)));
                    continue(index + usize(1));
                };
                i32(total)
            }
        }
    }
}
