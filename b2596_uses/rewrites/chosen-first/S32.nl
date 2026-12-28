fn widen(stack: ref<write,Stack>) -> bool {
    let size = len(array_span(stack@items));
    if (size > usize(1000000)) { return false; } else { };
    let bigger = match try_heap_array<Open>(size + size + usize(1)) { None => { return false; }, Some(x) => { x }, };
    loan_write(bigger) { |w|
        let to = array_span(w);
        let from = array_span(stack@items);
        loop (left = len(from)) {
            if (left == usize(0)) { break unit; } else { };
            let at = left - usize(1);
            assert(at < len(from) && at < len(to));
            store(element(to, at), read(element(from, at)));
            continue(at);
        }
    };
    let old = replace(stack@items, bigger);
    release_heap(old);
    true
}
fn scan(stack: ref<write,Stack>, text: span<read,u8>) -> Verdict {
    let n = len(text);
    loop (i = usize(0)) {
        if (i >= n) {
            return match pop(stack) { None => { Verdict::Balanced }, Some(open) => { Verdict::LeftOpen(open@at) }, };
        } else { };
        let b = read(element(text, i));
        if (is_closing(b)) {
            let wanted = match pop(stack) { None => { u8(0) }, Some(open) => { closing_for(open@kind) }, };
            if (wanted != b) { return Verdict::Mismatch(i); } else { };
        } else {
            if (closing_for(b) != u8(0)) {
                if (!push(stack, Open { kind: b, at: i })) { return Verdict::NoMemory; } else { };
            } else { };
        };
        continue(i + usize(1));
    }
}
