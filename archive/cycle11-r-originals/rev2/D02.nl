struct Grown { data: HeapArray<u32>, ok: bool }

fn copy_common(dst: span<write,u32>, src: span<read,u32>) -> unit {
    loop (i = usize(0)) {
        if (i < len(src)) {
            if (i < len(dst)) {
                store(element(dst, i), read(element(src, i)));
                continue(i + usize(1));
            } else { break unit; }
        } else { break unit; }
    }
}

fn regrow(old: HeapArray<u32>, n: usize) -> Grown {
    match try_heap_array<u32>(n) {
        None => { Grown { data: old, ok: false } },
        Some(fresh) => {
            loan_read(old) { |o|
                loan_write(fresh) { |f| copy_common(array_span(f), array_span(o)) }
            };
            release_heap(old);
            Grown { data: fresh, ok: true }
        },
    }
}

fn put(s: span<write,u32>, i: usize, x: u32) -> unit {
    if (i < len(s)) { store(element(s, i), x) } else { unit }
}

fn at(s: span<read,u32>, i: usize) -> u32 {
    if (i < len(s)) { read(element(s, i)) } else { u32(4000000000) }
}

fn main() -> unit {
    match try_heap_array<u32>(usize(2)) {
        None => { unit },
        Some(first) => {
            loan_write(first) { |w| put(array_span(w), usize(0), u32(70000)) };
            loan_write(first) { |w| put(array_span(w), usize(1), u32(80000)) };
            let Grown { data, ok } = regrow(first, usize(4));
            let a = loan_read(data) { |r| at(array_span(r), usize(0)) };
            let b = loan_read(data) { |r| at(array_span(r), usize(1)) };
            let c = loan_read(data) { |r| at(array_span(r), usize(2)) };
            assert(a == u32(70000));
            assert(b == u32(80000));
            if (ok) { assert(c == u32(0)); } else { assert(c == u32(4000000000)); };
            let Grown { data: kept, ok: again } = regrow(data, usize(18446744073709551615));
            let d = loan_read(kept) { |r| at(array_span(r), usize(1)) };
            release_heap(kept);
            let again_bit = if (again) { u8(1) } else { u8(0) };
            assert(again_bit == u8(0));
            assert(d == u32(80000));
            unit
        },
    }
}
