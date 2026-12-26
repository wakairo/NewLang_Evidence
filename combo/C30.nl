sum Job { Ready(HeapArray<u16>), Skipped(usize), }
fn prepare(n: usize) -> Job {
    match try_heap_array<u16>(n) {
        None => { Job::Skipped(n) },
        Some(d) => {
            let ok = loan_write(d) { |w|
                let s = array_span(w);
                if (usize(2) < len(s)) {
                    store(element(s, usize(2)), u16(300));
                    true
                } else { false }
            };
            if (ok) { Job::Ready(d) } else {
                release_heap(d);
                Job::Skipped(n)
            }
        },
    }
}
fn close(j: Job) -> usize {
    match j {
        Skipped(n) => { n },
        Ready(d) => {
            let v = loan_read(d) { |r|
                let s = array_span(r);
                if (usize(2) < len(s)) { read(element(s, usize(2))) } else { u16(0) }
            };
            release_heap(d);
            usize(v)
        },
    }
}
fn main() -> unit {
    let a = close(prepare(usize(2)));
    let b = close(prepare(usize(3)));
    let c = close(prepare(usize(0)));
    assert(a == usize(2));
    assert(b == usize(300));
    assert(c == usize(0));
    unit
}
