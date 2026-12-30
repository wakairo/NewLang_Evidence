struct Source { data: HeapArray<u8>, used: usize }
struct Sink { data: HeapArray<u8>, used: usize }

fn handoff(source: Source) -> Sink {
    let Source { data, used } = source;
    Sink { data: data, used: used }
}

fn copy_all(to: span<write,u8>, from: span<read,u8>) -> bool {
    if (len(to) < len(from)) { return false; } else { unit };
    copy_elements(subspan(to, usize(0), len(from)), from);
    true
}

fn grow(sink: ref<write,Sink>) -> bool {
    let n = read(sink@used);
    if (n > usize(4096)) { return false; } else { unit };
    match try_heap_array<u8>(n + usize(2)) {
        None => { false },
        Some(fresh) => {
            let ok = loan_write(fresh) { |w|
                let dst = array_span(w);
                let src = array_span(sink@data);
                if (n < len(dst) && n <= len(src)) {
                    if (copy_all(dst, subspan(src, usize(0), n))) {
                        store(element(dst, n), u8(211));
                        true
                    } else { false }
                } else { false }
            };
            if (ok) {
                let old = replace(sink@data, fresh);
                store(sink@used, n + usize(1));
                release_heap(old);
                true
            } else { release_heap(fresh); false }
        },
    }
}

fn publish(sink: ref<read,Sink>, out: span<write,u8>, used: ref<write,usize>) -> unit {
    let n = read(sink@used);
    let data = array_span(sink@data);
    if (n <= len(data) && n <= len(out)) {
        if (copy_all(out, subspan(data, usize(0), n))) { store(used, n); } else { unit }
    } else { unit }
}

export(c) fn rebox(nonnull input: span<read,u8>, nonnull out: span<write,u8>, nonnull used: ref<write,usize>) -> i32 {
    store(used, usize(0));
    let n = len(input);
    if (n > usize(4096)) { return i32(2); } else { unit };
    if (len(out) < n + usize(1)) { return i32(2); } else { unit };
    match try_heap_array<u8>(n + usize(1)) {
        None => { i32(3) },
        Some(data) => {
            let copied = loan_write(data) { |w| copy_all(array_span(w), input) };
            if (!copied) { release_heap(data); return i32(2); } else { unit };
            let sink = handoff(Source { data: data, used: n });
            let ok = loan_write(sink) { |item| grow(item) };
            if (ok || false) { loan_read(sink) { |item| publish(item, out, used) }; } else { unit };
            let Sink { data: final_data, used: logical } = sink;
            release_heap(final_data);
            if (ok) { i32(0) } else { i32(3) }
        },
    }
}
