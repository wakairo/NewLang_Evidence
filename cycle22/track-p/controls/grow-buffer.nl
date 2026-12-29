struct Editor { text: HeapArray<u8>, used: usize }

fn largest_text() -> usize { usize(1000000) }

fn larger_size(now: usize, needed: usize) -> usize {
    if (now <= largest_text() && now * usize(2) >= needed) {
        now * usize(2)
    } else {
        needed
    }
}

fn enlarged_bytes(old: span<read,u8>, size: usize) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(size) {
        None => { Option<HeapArray<u8>>::None },
        Some(fresh) => {
            let copied = loan_write(fresh) { |w|
                let to = array_span(w);
                if (len(old) <= len(to)) {
                    copy_elements(subspan(to, usize(0), len(old)), old);
                    true
                } else {
                    false
                }
            };
            if (copied) {
                Option<HeapArray<u8>>::Some(fresh)
            } else {
                release_heap(fresh);
                Option<HeapArray<u8>>::None
            }
        },
    }
}

fn reserve_text(editor: ref<write,Editor>, extra: usize) -> bool {
    let used = read(editor@used);
    if (used > largest_text() || extra > largest_text()) {
        return false;
    } else {
    };
    let needed = used + extra;
    let size = len(array_span(editor@text));
    if (needed <= size) {
        return true;
    } else {
    };
    match enlarged_bytes(array_span(editor@text), larger_size(size, needed)) {
        None => { false },
        Some(fresh) => {
            release_heap(replace(editor@text, fresh));
            true
        },
    }
}

fn append(editor: ref<write,Editor>, byte_value: u8) -> bool {
    if (reserve_text(editor, usize(1))) {
        let at = read(editor@used);
        let dst = array_span(editor@text);
        if (at < len(dst)) {
            store(element(dst, at), byte_value);
            store(editor@used, at + usize(1));
            true
        } else { false }
    } else { false }
}

fn run(editor: ref<write,Editor>, count: usize) -> usize {
    loop (at = usize(0)) {
        if (at < count) {
            if (append(editor, u8(73))) { continue(at + usize(1)); }
            else { break at; }
        } else { break at; }
    }
}

fn main() -> unit {
    match try_heap_array<u8>(usize(1)) {
        None => { unit },
        Some(initial) => {
            let editor = Editor { text: initial, used: usize(0) };
            let inserted = loan_write(editor) { |w| run(w, usize(2)) };
            let Editor { text, used } = editor;
            assert(used == inserted);
            let first = loan_read(text) { |r|
                let s = array_span(r);
                if (usize(0) < len(s)) { read(element(s, usize(0))) }
                else { u8(0) }
            };
            if (inserted > usize(0)) { assert(first == u8(73)) } else { unit };
            release_heap(text)
        },
    }
}
