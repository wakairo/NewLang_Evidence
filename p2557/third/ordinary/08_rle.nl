struct Buf { data: HeapArray<u8>, used: usize }
fn put(b: ref<write,Buf>, x: u8) -> bool {
    let d = array_span(b@data);
    let n = read(b@used);
    if (n >= len(d)) { return false; } else { unit };
    store(element(d, n), x);
    store(b@used, n + usize(1));
    true
}
fn run_length(s: span<read,u8>, from: usize) -> usize {
    if (from >= len(s)) { return usize(0); } else { unit };
    let c = read(element(s, from));
    loop (n = usize(1)) {
        if (n >= usize(255) || n >= { len(s) - from }) { return n; } else { unit };
        if (read(element(s, from + n)) == c) { continue(n + usize(1)); } else { return n; }
    }
}
fn pack(s: span<read,u8>, b: ref<write,Buf>) -> bool {
    loop (i = usize(0)) {
        if (i >= len(s)) { return true; } else { unit };
        let n = run_length(s, i);
        if (n == usize(0) || n > usize(255) || n > { len(s) - i }) { return false; } else { unit };
        let c = read(element(s, i));
        if (put(b, u8(n)) && put(b, c)) { continue(i + n); } else { return false; }
    }
}
fn compress(s: span<read,u8>) -> Option<Buf> {
    let n = len(s);
    if (n > usize(1000000)) { return Option<Buf>::None; } else { unit };
    match try_heap_array<u8>(n * usize(2)) {
        None => { Option<Buf>::None },
        Some(h) => {
            let b = Buf { data: h, used: usize(0) };
            let ok = loan_write(b) { |w| pack(s, w) };
            if (ok) { Option<Buf>::Some(b) } else {
                let Buf { data, used } = b;
                release_heap(data);
                Option<Buf>::None
            }
        },
    }
}
fn main() -> unit {
    let src = Array<u8,6>{u8(5), u8(5), u8(5), u8(9), u8(9), u8(1)};
    let out = loan_read(src) { |r| compress(array_span(r)) };
    match out {
        None => { unit },
        Some(b) => {
            let Buf { data, used } = b;
            let first = loan_read(data) { |r| let s = array_span(r); if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(0) } };
            release_heap(data);
            assert(used == usize(6));
            assert(first == u8(3));
        },
    }
}
