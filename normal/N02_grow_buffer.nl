struct Text { data: HeapArray<u8>, used: usize }
sum Push { Pushed(Text), Full(Text), }
fn grow(t: Text, want: usize) -> Push {
    match try_heap_array<u8>(want) {
        None => { return Push::Full(t); },
        Some(bigger) => {
            let Text { data, used } = t;
            let ok = loan_write(bigger) { |w|
                loan_read(data) { |r|
                    let to = array_span(w);
                    let from = array_span(r);
                    if (used <= len(to) && used <= len(from)) {
                        copy_elements(subspan(to, usize(0), used), subspan(from, usize(0), used));
                        true
                    } else { false }
                }
            };
            if (ok) {
                release_heap(data);
                return Push::Pushed(Text { data: bigger, used: used });
            } else {
                release_heap(bigger);
                return Push::Full(Text { data: data, used: used });
            }
        },
    }
}
fn push(t: ref<write,Text>, v: u8) -> bool {
    let out = array_span(t@data);
    let at = read(t@used);
    if (at < len(out)) {
        store(element(out, at), v);
        store(t@used, at + usize(1));
        true
    } else { false }
}
fn fill(t: ref<write,Text>, s: span<read,u8>, from: usize) -> usize {
    loop (i = from) {
        if (i < len(s)) {
            if (push(t, read(element(s, i)))) { continue(i + usize(1)); } else { return i; }
        } else { return i; }
    }
}
fn close(t: Text) -> usize {
    let Text { data, used } = t;
    let sum = loan_read(data) { |r|
        let all = array_span(r);
        if (used <= len(all)) { total(subspan(all, usize(0), used)) } else { usize(0) }
    };
    release_heap(data);
    sum
}
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(s)) {
            if (acc <= usize(1000000)) {
                let v = read(element(s, i));
                continue(i + usize(1), acc + usize(v));
            } else { return acc; }
        } else { return acc; }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match try_heap_array<u8>(usize(2)) {
        None => { usize(4242) },
        Some(d) => {
            let t = Text { data: d, used: usize(0) };
            let at = loan_write(t) { |w| fill(w, s, usize(0)) };
            if (at < len(s)) {
                match grow(t, len(s)) {
                    Full(old) => { add_cap(usize(50000), close(old)) },
                    Pushed(new) => {
                        let end = loan_write(new) { |w| fill(w, s, at) };
                        let sum = close(new);
                        if (end == len(s)) { sum } else { usize(60000) }
                    },
                }
            } else { close(t) }
        },
    }
}
