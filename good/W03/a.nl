struct Buf { data: HeapArray<u32>, used: usize }
sum Pushed { Stored(Buf), Full(Buf), }

fn capacity(b: ref<read,Buf>) -> usize { len(array_span(b@data)) }

fn put(b: ref<write,Buf>, x: u32) -> bool {
    let s = array_span(b@data);
    let at = read(b@used);
    if (at < len(s)) {
        store(element(s, at), x);
        store(b@used, at + usize(1));
        true
    } else { false }
}

fn grow(b: Buf) -> Pushed {
    let cap = loan_read(b) { |r| capacity(r) };
    if (cap > usize(1000)) { return Pushed::Full(b); } else { };
    let double = cap * usize(2);
    let bigger = double + usize(1);
    match try_heap_array<u32>(bigger) {
        None => { Pushed::Full(b) },
        Some(fresh) => {
            let Buf { data, used } = b;
            loan_write(fresh) { |w|
                let to = array_span(w);
                loan_read(data) { |r|
                    let from = array_span(r);
                    if (len(from) <= len(to)) { copy_elements(subspan(to, usize(0), len(from)), from); } else { };
                };
            };
            release_heap(data);
            Pushed::Stored(Buf { data: fresh, used: used })
        },
    }
}

fn push(b: Buf, x: u32) -> Pushed {
    let room = loan_write(b) { |w| put(w, x) };
    if (room) { return Pushed::Stored(b); } else { };
    match grow(b) {
        Full(old) => { Pushed::Full(old) },
        Stored(g) => {
            let ok = loan_write(g) { |w| put(w, x) };
            if (ok) { Pushed::Stored(g) } else { Pushed::Full(g) }
        },
    }
}

fn total(b: Buf) -> u32 {
    let used = b@used;
    let t = loan_read(b) { |r|
        let s = array_span(r@data);
        loop (i = usize(0), acc = u32(0)) {
            if (i < used && i < len(s)) {
                let x = read(element(s, i));
                if (acc < u32(1000000000) && x < u32(1000000000)) { continue(i + usize(1), acc + x); } else { break acc; }
            } else { break acc; }
        }
    };
    let Buf { data, used: n } = b;
    release_heap(data);
    t
}

export(c) fn push_three(a: u32, b: u32, c: u32) -> u64 {
    let start = match try_heap_array<u32>(usize(1)) {
        None => { return u64(0); },
        Some(d) => { Buf { data: d, used: usize(0) } },
    };
    let one = match push(start, a) {
        Stored(x) => { x },
        Full(x) => { return u64(total(x)) + u64(1000000); },
    };
    let two = match push(one, b) {
        Stored(x) => { x },
        Full(x) => { return u64(total(x)) + u64(2000000); },
    };
    match push(two, c) {
        Stored(x) => { u64(total(x)) },
        Full(x) => { u64(total(x)) + u64(3000000) },
    }
}
