struct Unsent { data: HeapArray<u8>, at: usize }
sum Sent { Done(usize), Refused(Unsent), }
struct Tally { ok: bool, at: usize, sum: usize }
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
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
fn load(s: span<read,u8>) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            loan_write(d) { |w| copy_elements(array_span(w), s) };
            Option<HeapArray<u8>>::Some(d)
        },
    }
}
fn finish(d: HeapArray<u8>) -> usize {
    let t = loan_read(d) { |r| total(array_span(r)) };
    release_heap(d);
    t
}
fn work(d: HeapArray<u8>, x: u8) -> Sent {
    let n = loan_read(d) { |r| len(array_span(r)) };
    let Tally { ok, at, sum } = loop (i = usize(0), sum = usize(0)) {
        if (i < n) {
            let v = loan_read(d) { |r| get(array_span(r), i) };
            if (v == x) { break Tally { ok: false, at: i, sum: sum }; } else {
                if (sum <= usize(1000000)) { continue(i + usize(1), sum + usize(v)); } else {
                    break Tally { ok: false, at: i, sum: sum };
                }
            }
        } else { break Tally { ok: true, at: i, sum: sum }; }
    };
    if (ok) {
        release_heap(d);
        Sent::Done(sum)
    } else { Sent::Refused(Unsent { data: d, at: at }) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match load(s) {
        None => { usize(4242) },
        Some(d) => {
            match work(d, x) {
                Done(sum) => { sum },
                Refused(u) => {
                    let Unsent { data, at } = u;
                    let t = finish(data);
                    let shifted = add_cap(usize(10000), t);
                    add_cap(shifted, at)
                },
            }
        },
    }
}
