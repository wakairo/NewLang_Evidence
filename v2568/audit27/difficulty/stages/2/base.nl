fn append_to(dst: span<write,u8>, input: span<read,u8>, marker: u8) -> bool {
    let n = len(input);
    if (n < len(dst)) {
        copy_elements(subspan(dst, usize(0), n), input);
        store(element(dst, n), marker);
        true
    } else { false }
}

fn publish(a: span<read,u8>, b: span<read,u8>,
           left: span<write,u8>, right: span<write,u8>,
           left_used: ref<write,usize>, right_used: ref<write,usize>) -> bool {
    if (len(a) > len(left) || len(b) > len(right)) { return false; } else { unit };
    copy_elements(subspan(left, usize(0), len(a)), a);
    copy_elements(subspan(right, usize(0), len(b)), b);
    store(left_used, len(a));
    store(right_used, len(b));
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
    match try_heap_array<u8>(width) {
        None => { i32(3) },
        Some(a) => {
            match try_heap_array<u8>(width) {
                None => { release_heap(a); i32(3) },
                Some(b) => {
                    let left_ready = loan_write(a) { |w| append_to(array_span(w), input, u8(17)) };
                    let right_ready = loan_write(b) { |w| append_to(array_span(w), input, u8(211)) };
                    let done = if (left_ready && right_ready && mode != u8(2)) {
                        loan_read(a) { |ar|
                            loan_read(b) { |br|
                                publish(array_span(ar), array_span(br), left, right, left_used, right_used)
                            }
                        }
                    } else { false };
                    release_heap(b);
                    release_heap(a);
                    if (done) { i32(0) } else { i32(3) }
                },
            }
        },
    }
}
