struct Text { data: HeapArray<u8>, used: usize }

fn new_text() -> Option<Text> {
    match try_heap_array<u8>(usize(4)) {
        None => { Option<Text>::None },
        Some(data) => { Option<Text>::Some(Text { data: data, used: usize(0) }) },
    }
}

fn reserve(t: ref<write,Text>, need: usize) -> bool {
    let room = len(array_span(t@data));
    if (need <= room) { return true; } else { };
    if (need > usize(1000000)) { return false; } else { };
    match try_heap_array<u8>(need * usize(2)) {
        None => { false },
        Some(bigger) => {
            let copied = loan_write(bigger) { |w|
                let to = array_span(w);
                let from = array_span(t@data);
                if (len(from) <= len(to)) {
                    copy_elements(subspan(to, usize(0), len(from)), from);
                    true
                } else { false }
            };
            release_heap(replace(t@data, bigger));
            copied
        },
    }
}

fn append(t: ref<write,Text>, piece: span<read,u8>) -> bool {
    let used = read(t@used);
    let extra = len(piece);
    if (used > usize(1000000) || extra > usize(1000000)) { return false; } else { };
    let end = used + extra;
    let all = array_span(t@data);
    if (!reserve(t, end)) { return false; } else { };
    if (used <= len(all) && extra <= len(all) - used) {
        copy_elements(subspan(all, used, extra), piece);
        store(t@used, end);
        true
    } else { false }
}

fn append_name(t: ref<write,Text>, name: span<read,u8>) -> bool {
    let comma = Array<u8,2>{u8(44), u8(32)};
    let ready = if (read(t@used) == usize(0)) { true } else {
        loan_read(comma) { |c| append(t, array_span(c)) }
    };
    ready && append(t, name)
}

fn hash(t: ref<read,Text>) -> m32 {
    let all = array_span(t@data);
    loop (i = usize(0), h = m32(17)) {
        if (i < read(t@used) && i < len(all)) {
            continue(i + usize(1), h * m32(31) + m32(usize(read(element(all, i)))));
        } else { break h; }
    }
}

fn equals(t: ref<read,Text>, want: span<read,u8>) -> bool {
    let all = array_span(t@data);
    if (read(t@used) != len(want)) { return false; } else { };
    loop (i = usize(0)) {
        if (i < len(want) && i < len(all)) {
            if (read(element(all, i)) == read(element(want, i))) { continue(i + usize(1)); } else { break false; }
        } else { break i == len(want); }
    }
}

fn end_text(t: Text) -> unit {
    let Text { data, used } = t;
    release_heap(data)
}

fn main() -> unit {
    match new_text() {
        None => { assert(false); },
        Some(t) => {
            let a = Array<u8,4>{u8(83), u8(97), u8(116), u8(111)};
            let b = Array<u8,6>{u8(83), u8(117), u8(122), u8(117), u8(107), u8(105)};
            let c = Array<u8,9>{u8(84), u8(97), u8(107), u8(97), u8(104), u8(97), u8(115), u8(104), u8(105)};
            let start = loan_read(t) { |r| hash(r) };
            assert(start == m32(17));
            let ok_a = loan_write(t) { |w| loan_read(a) { |r| append_name(w, array_span(r)) } };
            let ok_b = loan_write(t) { |w| loan_read(b) { |r| append_name(w, array_span(r)) } };
            let ok_c = loan_write(t) { |w| loan_read(c) { |r| append_name(w, array_span(r)) } };
            assert(ok_a && ok_b && ok_c);
            let want = Array<u8,23>{
                u8(83), u8(97), u8(116), u8(111), u8(44), u8(32), u8(83), u8(117), u8(122), u8(117), u8(107), u8(105), u8(44), u8(32), u8(84), u8(97),
                u8(107), u8(97), u8(104), u8(97), u8(115), u8(104), u8(105)
            };
            let same = loan_read(t) { |r| loan_read(want) { |s| equals(r, array_span(s)) } };
            assert(same);
            end_text(t);
        },
    }
}
