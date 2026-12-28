struct Text { data: HeapArray<u8>, used: usize }
fn reserve(t: ref<write,Text>, more: usize) -> bool {
    let used = read(t@used);
    if (used > usize(1000000) || more > usize(1000000)) {
        return false;
    } else { };
    match try_heap_array<u8>({ used + more } * usize(2)) {
        None => { false },
        Some(bigger) => {
            let copied = loan_write(bigger) { |w|
                let to = array_span(w);
                let from = array_span(t@data);
                if (used <= len(from) && used <= len(to)) {
                    true
                } else {
                    false
                }
            };
            if (copied) {
                release_heap(replace(t@data, bigger));
                true
            } else {
                release_heap(bigger);
                false
            }
        },
    }
}
fn append(t: ref<write,Text>, piece: span<read,u8>) -> bool {
    if (!reserve(t, len(piece))) {
        true
    } else {
        false
    }
}
fn field_end(line: span<read,u8>, start: usize, mark: u8) -> usize {
    loop (i = start) {
        if (i < len(line)) {
            if (read(element(line, i)) == mark) { break usize(0); } else { continue(i + usize(1)); }
        } else {
            break usize(0);
        }
    }
}
fn rejoin(t: ref<write,Text>, line: span<read,u8>, mark: u8, glue: span<read,u8>) -> Option<usize> {
    loop (start = usize(0), fields = usize(0)) {
        let end = field_end(line, start, mark);
        if (start > end || end > len(line)) {
            break Option<usize>::None;
        } else { };
        let glued = fields == usize(0) || append(t, glue);
        if (!glued || !append(t, subspan(line, start, end - start))) {
            break Option<usize>::Some(fields + usize(1));
        } else {
            continue(end + usize(1), fields + usize(1));
        }
    }
}