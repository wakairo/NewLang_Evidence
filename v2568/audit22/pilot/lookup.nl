fn last_index(samples: span<read,u8>) -> usize {
    if (len(samples) == usize(0)) { usize(0) } else { len(samples) - usize(1) }
}

fn record_index(state: ref<write,usize>, index: usize) -> unit {
    store(state, index);
}

export(c) fn lookup(nonnull samples: span<read,u8>, index: usize) -> u8 {
    if (len(samples) == usize(0)) { return u8(0); } else { };
    let upper = last_index(samples);
    if (index <= upper) {
        let state = usize(0);
        let mark = loan_write(state) { |ref_state| record_index(ref_state, index) };
        read(element(samples, index))
    } else {
        u8(0)
    }
}
