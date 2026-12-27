struct Log { data: HeapArray<u8>, used: usize, writes: u32 }
fn add(t: ref<write,Log>, x: u8) -> bool {
    let out = array_span(t@data);
    if (read(t@used) < len(out)) {
        store(t@writes, u32(1));
        store(element(out, read(t@used)), x);
        store(t@used, read(t@used) + usize(1));
        true
    } else { false }
}
fn run(n: usize) -> u32 {
    let b = match try_heap_array<u8>(n) { Some(v) => { v }, None => { return u32(900); } };
    let t = Log { data: b, used: usize(0), writes: u32(0) };
    let a = loan_write(t) { |w| add(w, u8(65)) };
    let c = loan_write(t) { |w| add(w, u8(66)) };
    let last = loan_read(t) { |r|
        let s = array_span(r@data);
        let k = read(r@used);
        if (k > usize(0)) {
            let j = k - usize(1);
            if (j < len(s)) {
                let w = read(r@writes) % u32(100);
                u32(read(element(s, j))) + w
            } else { u32(901) }
        } else { u32(902) }
    };
    let Log { data, used, writes } = t;
    release_heap(data);
    last
}
fn main() -> unit {
    let a = run(usize(4));
    assert(a == u32(67));
    let b = run(usize(1));
    assert(b == u32(66));
    let c = run(usize(0));
    assert(c == u32(902));
}
