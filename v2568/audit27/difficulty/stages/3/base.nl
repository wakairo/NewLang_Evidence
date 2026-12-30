struct Incoming { first: HeapArray<u8>, second: HeapArray<u8> }
struct Prepared { first: HeapArray<u8>, second: HeapArray<u8>, disposition: u8 }

fn append_to(dst: span<write,u8>, input: span<read,u8>, marker: u8) -> bool {
    let n = len(input);
    if (n < len(dst)) {
        copy_elements(subspan(dst, usize(0), n), input);
        store(element(dst, n), marker);
        true
    } else { false }
}

fn prepare(incoming: Incoming, input: span<read,u8>, mode: u8) -> Prepared {
    let Incoming { first, second } = incoming;
    let left_ready = loan_write(first) { |w| append_to(array_span(w), input, u8(17)) };
    let right_ready = loan_write(second) { |w| append_to(array_span(w), input, u8(211)) };
    let disposition = if (!left_ready || !right_ready || mode == u8(2)) {
        u8(2)
    } else {
        if (mode == u8(1)) { u8(1) } else { u8(0) }
    };
    Prepared { first: first, second: second, disposition: disposition }
}

fn finish(prepared: Prepared, left: span<write,u8>, right: span<write,u8>,
          left_used: ref<write,usize>, right_used: ref<write,usize>) -> i32 {
    let Prepared { first, second, disposition } = prepared;
    let done = if (disposition <= u8(1)) {
        loan_read(first) { |ar|
            loan_read(second) { |br|
                let a = array_span(ar);
                let b = array_span(br);
                if (len(a) <= len(left) && len(b) <= len(right)) {
                    copy_elements(subspan(left, usize(0), len(a)), a);
                    copy_elements(subspan(right, usize(0), len(b)), b);
                    store(left_used, len(a));
                    store(right_used, len(b));
                    true
                } else { false }
            }
        }
    } else { false };
    release_heap(second);
    release_heap(first);
    if (done) { i32(0) } else { i32(3) }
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
        Some(first) => {
            match try_heap_array<u8>(width) {
                None => { release_heap(first); i32(3) },
                Some(second) => {
                    let incoming = Incoming { first: first, second: second };
                    let prepared = prepare(incoming, input, mode);
                    finish(prepared, left, right, left_used, right_used)
                },
            }
        },
    }
}
