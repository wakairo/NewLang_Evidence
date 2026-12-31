fn at(input: span<read,u8>, start: usize, step: usize) -> u8 {
    if (start < usize(16) && step < usize(16)) {
        let position = start + step;
        if (position < len(input)) { read(element(input, position)) } else { u8(0) }
    } else { u8(0) }
}

export(c) fn select_bytes(nonnull input: span<read,u8>, nonnull output: span<write,u8>,
                          start_value: u8, count_value: u8, cutoff: u8, capacity_value: u8) -> i32 {
    let start = usize(start_value);
    let count = usize(count_value);
    let capacity = usize(capacity_value);
    if (len(input) != usize(16) || len(output) != usize(16) ||
        capacity > usize(16) || start > usize(16) || count > usize(16) - start) {
        return i32(0) - i32(1);
    } else { unit };
    let total = loop (step = usize(0), hits = usize(0)) {
        if (step >= count || step >= usize(16)) { break hits; } else { unit };
        let value = at(input, start, step);
        let new_hits = if (value >= cutoff && hits < usize(16)) { hits + usize(1) } else { hits };
        continue(step + usize(1), new_hits);
    };
    if (total > capacity) { return i32(0) - i32(2); } else { unit };
    loop (step = usize(0), index = usize(0)) {
        if (step >= count || step >= usize(16)) { break unit; } else { unit };
        let value = at(input, start, step);
        let next = if (value >= cutoff && index < len(output) && index < usize(16)) {
            store(element(output, index), value);
            index + usize(1)
        } else { index };
        continue(step + usize(1), next);
    };
    if (total <= usize(16)) { i32(total) } else { i32(0) - i32(1) }
}
