struct Inflate { mode: u32, whave: u32, wnext: u32, window: HeapArray<u8> }

fn copy_into(from: span<read,u8>, to: span<write,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(from)) {
            if (i < len(to)) {
                store(element(to, i), read(element(from, i)));
                continue(i + usize(1));
            } else { return unit; }
        } else { return unit; }
    }
}

fn state_ok(st: ref<read,Inflate>) -> bool {
    let mode = read(st@mode);
    if (mode < u32(16180)) { false } else { mode <= u32(16211) }
}

fn get_dictionary(st: ref<read,Inflate>, dictionary: Option<span<write,u8>>, length: Option<span<write,u32>>) -> i32 {
    if (state_ok(st)) { unit } else { return i32(-2); };
    let window = array_span(st@window);
    let have = usize(read(st@whave));
    let next = usize(read(st@wnext));
    if (have > len(window)) { return i32(-2); } else { unit };
    if (next > have) { return i32(-2); } else { unit };
    match dictionary {
        None => { unit },
        Some(d) => {
            if (have > len(d)) { return i32(-5); } else { unit };
            let tail = have - next;
            copy_into(subspan(window, next, tail), subspan(d, usize(0), tail));
            copy_into(subspan(window, usize(0), next), subspan(d, tail, next));
        },
    };
    match length {
        None => { unit },
        Some(n) => { if (len(n) > usize(0)) { store(element(n, usize(0)), read(st@whave)) } else { unit } },
    };
    i32(0)
}

fn fill(to: span<write,u8>) -> unit {
    loop (i = usize(0), x = u32(3)) {
        if (i < len(to)) {
            let y = x % u32(251);
            store(element(to, i), u8(y));
            continue(i + usize(1), y + u32(7));
        } else { return unit; }
    }
}

fn go(n: usize, have: u32, next: u32, d: span<write,u8>, l: span<write,u32>) -> i32 {
    match try_heap_array<u8>(n) {
        None => { i32(-100) },
        Some(w) => {
            loan_write(w) { |p| fill(array_span(p)) };
            let st = Inflate { mode: u32(16191), whave: have, wnext: next, window: w };
            let r = loan_read(st) { |p| get_dictionary(p, Option<span<write,u8>>::Some(d), Option<span<write,u32>>::Some(l)) };
            let Inflate { mode, whave, wnext, window } = st;
            release_heap(window);
            r
        },
    }
}

fn main() -> unit {
    let d = Array<u8,2>{u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    let r = loan_write(d) { |q| loan_write(l) { |z| go(usize(2), u32(2), u32(1), array_span(q), array_span(z)) } };
    unit
}
