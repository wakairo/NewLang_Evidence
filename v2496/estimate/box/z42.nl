struct Ct { freq: u16, len: u16 }

fn smaller(tree: ref<read,Array<Ct,16>>, n: usize, m: usize, depth: ref<read,Array<u8,16>>) -> bool {
    if (n >= usize(16)) { return false; } else { unit };
    if (m >= usize(16)) { return false; } else { unit };
    let t = array_span(tree);
    let d = array_span(depth);
    let a = read(element(t, n));
    let b = read(element(t, m));
    let Ct { freq, len } = a;
    let fa = freq;
    let fb = freq_of(b);
    if (fa < fb) { return true; } else { unit };
    if (fa == fb) { read(element(d, n)) <= read(element(d, m)) } else { false }
}

fn freq_of(c: Ct) -> u16 { let Ct { freq, len } = c; freq }

fn pqdownheap(heap: ref<write,Array<usize,16>>, heap_len: usize, depth: ref<read,Array<u8,16>>, tree: ref<read,Array<Ct,16>>, start: usize) -> unit {
    if (heap_len >= usize(16)) { return unit; } else { unit };
    if (start > heap_len) { return unit; } else { unit };
    let h = array_span(heap);
    let v = read(element(h, start));
    loop (k = start) {
        if (k > usize(7)) { store(element(h, k), v); return unit; } else { unit };
        let left = k * usize(2);
        if (left > heap_len) { store(element(h, k), v); return unit; } else { unit };
        let right = left + usize(1);
        let j = if (left < heap_len) {
            if (smaller(tree, read(element(h, right)), read(element(h, left)), depth)) { right } else { left }
        } else { left };
        let w = read(element(h, j));
        if (smaller(tree, v, w, depth)) { store(element(h, k), v); return unit; } else { unit };
        store(element(h, k), w);
        continue(j);
    }
}

fn main() -> unit { unit }
