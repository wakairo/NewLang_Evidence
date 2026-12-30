fn append_to(dst: span<write,u8>, input: span<read,u8>, marker: u8) -> bool {
    let n = len(input);
    if (n < len(dst)) {
        copy_elements(subspan(dst, usize(0), n), input);
        store(element(dst, n), marker);
        true
    } else { false }
}

fn prepare(bytes: span<write,u8>, input: span<read,u8>, width: usize) -> bool {
    if (width > len(bytes)) { return false; } else { unit };
    if (width > len(bytes) - width) { return false; } else { unit };
    let left_ready = append_to(subspan(bytes, usize(0), width), input, u8(17));
    let right_ready = append_to(subspan(bytes, width, width), input, u8(211));
    left_ready && right_ready
}

fn publish(bytes: span<read,u8>, width: usize,
           left: span<write,u8>, right: span<write,u8>,
           left_used: ref<write,usize>, right_used: ref<write,usize>) -> bool {
    if (width > len(bytes)) { return false; } else { unit };
    if (width > len(bytes) - width || width > len(left) || width > len(right)) {
        return false;
    } else { unit };
    copy_elements(subspan(left, usize(0), width), subspan(bytes, usize(0), width));
    copy_elements(subspan(right, usize(0), width), subspan(bytes, width, width));
    store(left_used, width);
    store(right_used, width);
    true
}

export(c) fn update_pair(nonnull input: span<read,u8>,
                         nonnull left: span<write,u8>, nonnull right: span<write,u8>,
                         nonnull left_used: ref<write,usize>, nonnull right_used: ref<write,usize>,
                         mode: u8) -> i32 {
    let n = len(input);
    if (mode > u8(2) || n > usize(4096)) { return i32(2); } else { unit };
    let width = n + usize(1);
    if (width > len(left) || width > len(right)) { return i32(2); } else { unit };
    match try_heap_array<u8>(width + width) {
        None => { i32(3) },
        Some(storage) => {
            let ready = loan_write(storage) { |w| prepare(array_span(w), input, width) };
            let done = if (ready && mode != u8(2)) {
                loan_read(storage) { |r| publish(array_span(r), width, left, right, left_used, right_used) }
            } else { false };
            release_heap(storage);
            if (done) { i32(0) } else { i32(3) }
        },
    }
}
