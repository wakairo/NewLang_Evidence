struct Inflate_0 { mode: u32, whave: u32, wnext: u32, window: HeapArray<u8> }
fn copy_into_0(from: span<read,u8>, to: span<write,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(from)) {
            if (i < len(to)) {
                store(element(to, i), read(element(from, i)));
                continue(i + usize(1));
            } else { return unit; }
        } else { return unit; }
    }
}
fn state_ok_0(st: ref<read,Inflate_0>) -> bool {
    let mode = read(st@mode);
    if (mode < u32(16180)) { false } else { mode <= u32(16211) }
}
fn get_dictionary_0(st: ref<read,Inflate_0>, dictionary: Option<span<write,u8>>, length: Option<span<write,u32>>) -> i32 {
    if (state_ok_0(st)) { unit } else { return i32(-2); };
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
            copy_into_0(subspan(window, next, tail), subspan(d, usize(0), tail));
            copy_into_0(subspan(window, usize(0), next), subspan(d, tail, next));
        },
    };
    match length {
        None => { unit },
        Some(n) => { if (len(n) > usize(0)) { store(element(n, usize(0)), read(st@whave)) } else { unit } },
    };
    i32(0)
}
fn fill_0(to: span<write,u8>) -> unit {
    loop (i = usize(0), x = u32(3)) {
        if (i < len(to)) {
            let y = x % u32(251);
            store(element(to, i), u8(y));
            continue(i + usize(1), y + u32(7));
        } else { return unit; }
    }
}
fn t0_0() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_0(array_span(p)) };
    let st = Inflate_0 { mode: u32(16191), whave: u32(8), wnext: u32(3), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_0(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(8))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(8));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(24));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(31));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(38));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(45));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(52));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(3));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(10));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(17));
    let Inflate_0 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t1_0() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_0(array_span(p)) };
    let st = Inflate_0 { mode: u32(16191), whave: u32(8), wnext: u32(0), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_0(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(8))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(8));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(3));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(10));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(17));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(24));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(31));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(38));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(45));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(52));
    let Inflate_0 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t2_0() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_0(array_span(p)) };
    let st = Inflate_0 { mode: u32(16191), whave: u32(5), wnext: u32(5), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_0(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(8))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(5));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(3));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(10));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(17));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(24));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(31));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let Inflate_0 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t3_0() -> unit {
    let d = Array<u8,12>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_0(array_span(p)) };
    let st = Inflate_0 { mode: u32(16191), whave: u32(8), wnext: u32(3), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_0(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(12))), Option<span<write,u32>>::None) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(24));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(31));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(38));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(45));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(52));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(3));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(10));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(17));
    let g8 = loan_read(d) { |q| read(element(array_span(q), usize(8))) };
    assert(g8 == u8(0));
    let g9 = loan_read(d) { |q| read(element(array_span(q), usize(9))) };
    assert(g9 == u8(0));
    let g10 = loan_read(d) { |q| read(element(array_span(q), usize(10))) };
    assert(g10 == u8(0));
    let g11 = loan_read(d) { |q| read(element(array_span(q), usize(11))) };
    assert(g11 == u8(0));
    let Inflate_0 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t4_0() -> unit {
    let d = Array<u8,2>{u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(0)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_0(array_span(p)) };
    let st = Inflate_0 { mode: u32(16191), whave: u32(0), wnext: u32(0), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_0(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(0))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(0));
    let Inflate_0 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t5_0() -> unit {
    let d = Array<u8,4>{u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(0)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_0(array_span(p)) };
    let st = Inflate_0 { mode: u32(16191), whave: u32(0), wnext: u32(0), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_0(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(4))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(0));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let Inflate_0 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t6_0() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_0(array_span(p)) };
    let st = Inflate_0 { mode: u32(16191), whave: u32(8), wnext: u32(7), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_0(p, Option<span<write,u8>>::None, Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(8));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let Inflate_0 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t7_0() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_0(array_span(p)) };
    let st = Inflate_0 { mode: u32(16191), whave: u32(8), wnext: u32(7), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_0(p, Option<span<write,u8>>::None, Option<span<write,u32>>::None) } } };
    assert(r == i32(0));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let Inflate_0 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t8_0() -> unit {
    let d = Array<u8,7>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_0(array_span(p)) };
    let st = Inflate_0 { mode: u32(16191), whave: u32(8), wnext: u32(3), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_0(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(7))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(-5));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let Inflate_0 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t9_0() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_0(array_span(p)) };
    let st = Inflate_0 { mode: u32(16100), whave: u32(8), wnext: u32(3), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_0(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(8))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(-2));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let Inflate_0 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t10_0() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_0(array_span(p)) };
    let st = Inflate_0 { mode: u32(16300), whave: u32(8), wnext: u32(3), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_0(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(8))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(-2));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let Inflate_0 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t11_0() -> unit {
    let d = Array<u8,12>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_0(array_span(p)) };
    let st = Inflate_0 { mode: u32(16191), whave: u32(9), wnext: u32(3), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_0(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(12))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(-2));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let g8 = loan_read(d) { |q| read(element(array_span(q), usize(8))) };
    assert(g8 == u8(0));
    let g9 = loan_read(d) { |q| read(element(array_span(q), usize(9))) };
    assert(g9 == u8(0));
    let g10 = loan_read(d) { |q| read(element(array_span(q), usize(10))) };
    assert(g10 == u8(0));
    let g11 = loan_read(d) { |q| read(element(array_span(q), usize(11))) };
    assert(g11 == u8(0));
    let Inflate_0 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn t12_0() -> unit {
    let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let l = Array<u32,1>{u32(99)};
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(w) => {
    loan_write(w) { |p| fill_0(array_span(p)) };
    let st = Inflate_0 { mode: u32(16191), whave: u32(5), wnext: u32(6), window: w };
    let r = loan_read(st) { |p| loan_write(d) { |q| loan_write(l) { |z| get_dictionary_0(p, Option<span<write,u8>>::Some(subspan(array_span(q), usize(0), usize(8))), Option<span<write,u32>>::Some(array_span(z))) } } };
    assert(r == i32(-2));
    let told = loan_read(l) { |z| read(element(array_span(z), usize(0))) };
    assert(told == u32(99));
    let g0 = loan_read(d) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(d) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(d) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    let g4 = loan_read(d) { |q| read(element(array_span(q), usize(4))) };
    assert(g4 == u8(0));
    let g5 = loan_read(d) { |q| read(element(array_span(q), usize(5))) };
    assert(g5 == u8(0));
    let g6 = loan_read(d) { |q| read(element(array_span(q), usize(6))) };
    assert(g6 == u8(0));
    let g7 = loan_read(d) { |q| read(element(array_span(q), usize(7))) };
    assert(g7 == u8(0));
    let Inflate_0 { mode, whave, wnext, window } = st;
    release_heap(window);
        },
    }
}
fn main_0() -> unit {
    t0_0();
    t1_0();
    t2_0();
    t3_0();
    t4_0();
    t5_0();
    t6_0();
    t7_0();
    t8_0();
    t9_0();
    t10_0();
    t11_0();
    t12_0();
    unit
}
struct Deflate_1 { bi_valid: i32, bi_buf: u16, pending: usize, pending_buf: HeapArray<u8> }
fn put_byte_1(s: ref<write,Deflate_1>, c: u8) -> unit {
    let out = array_span(s@pending_buf);
    let at = read(s@pending);
    let size = len(out);
    assert(at < size);
    store(element(out, at), c);
    store(s@pending, at + usize(1))
}
fn put_short_1(s: ref<write,Deflate_1>, w: u16) -> unit {
    put_byte_1(s, u8(w % u16(256)));
    put_byte_1(s, u8(w / u16(256)))
}
fn bi_flush_1(s: ref<write,Deflate_1>) -> unit {
    let valid = read(s@bi_valid);
    let buf = read(s@bi_buf);
    if (valid == i32(16)) {
        put_short_1(s, buf);
        store(s@bi_buf, u16(0));
        store(s@bi_valid, i32(0))
    } else {
        if (valid >= i32(8)) {
            put_byte_1(s, u8(buf % u16(256)));
            store(s@bi_buf, buf / u16(256));
            store(s@bi_valid, valid - i32(8))
        } else { unit }
    }
}
fn t0_1() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(o) => {
    let s = Deflate_1 { bi_valid: i32(0), bi_buf: u16(0), pending: usize(0), pending_buf: o };
    loan_write(s) { |p| bi_flush_1(p) };
    let v = loan_read(s) { |p| read(p@bi_valid) };
    assert(v == i32(0));
    let b = loan_read(s) { |p| read(p@bi_buf) };
    assert(b == u16(0));
    let n = loan_read(s) { |p| read(p@pending) };
    assert(n == usize(0));
    let Deflate_1 { bi_valid, bi_buf, pending, pending_buf } = s;
    let g0 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    release_heap(pending_buf);
        },
    }
}
fn t1_1() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(o) => {
    let s = Deflate_1 { bi_valid: i32(7), bi_buf: u16(85), pending: usize(1), pending_buf: o };
    loan_write(s) { |p| bi_flush_1(p) };
    let v = loan_read(s) { |p| read(p@bi_valid) };
    assert(v == i32(7));
    let b = loan_read(s) { |p| read(p@bi_buf) };
    assert(b == u16(85));
    let n = loan_read(s) { |p| read(p@pending) };
    assert(n == usize(1));
    let Deflate_1 { bi_valid, bi_buf, pending, pending_buf } = s;
    let g0 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    release_heap(pending_buf);
        },
    }
}
fn t2_1() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(o) => {
    let s = Deflate_1 { bi_valid: i32(8), bi_buf: u16(171), pending: usize(0), pending_buf: o };
    loan_write(s) { |p| bi_flush_1(p) };
    let v = loan_read(s) { |p| read(p@bi_valid) };
    assert(v == i32(0));
    let b = loan_read(s) { |p| read(p@bi_buf) };
    assert(b == u16(0));
    let n = loan_read(s) { |p| read(p@pending) };
    assert(n == usize(1));
    let Deflate_1 { bi_valid, bi_buf, pending, pending_buf } = s;
    let g0 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(171));
    let g1 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    release_heap(pending_buf);
        },
    }
}
fn t3_1() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(o) => {
    let s = Deflate_1 { bi_valid: i32(13), bi_buf: u16(6844), pending: usize(2), pending_buf: o };
    loan_write(s) { |p| bi_flush_1(p) };
    let v = loan_read(s) { |p| read(p@bi_valid) };
    assert(v == i32(5));
    let b = loan_read(s) { |p| read(p@bi_buf) };
    assert(b == u16(26));
    let n = loan_read(s) { |p| read(p@pending) };
    assert(n == usize(3));
    let Deflate_1 { bi_valid, bi_buf, pending, pending_buf } = s;
    let g0 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(188));
    let g3 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    release_heap(pending_buf);
        },
    }
}
fn t4_1() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(o) => {
    let s = Deflate_1 { bi_valid: i32(15), bi_buf: u16(32767), pending: usize(3), pending_buf: o };
    loan_write(s) { |p| bi_flush_1(p) };
    let v = loan_read(s) { |p| read(p@bi_valid) };
    assert(v == i32(7));
    let b = loan_read(s) { |p| read(p@bi_buf) };
    assert(b == u16(127));
    let n = loan_read(s) { |p| read(p@pending) };
    assert(n == usize(4));
    let Deflate_1 { bi_valid, bi_buf, pending, pending_buf } = s;
    let g0 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(255));
    release_heap(pending_buf);
        },
    }
}
fn t5_1() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(o) => {
    let s = Deflate_1 { bi_valid: i32(16), bi_buf: u16(48879), pending: usize(0), pending_buf: o };
    loan_write(s) { |p| bi_flush_1(p) };
    let v = loan_read(s) { |p| read(p@bi_valid) };
    assert(v == i32(0));
    let b = loan_read(s) { |p| read(p@bi_buf) };
    assert(b == u16(0));
    let n = loan_read(s) { |p| read(p@pending) };
    assert(n == usize(2));
    let Deflate_1 { bi_valid, bi_buf, pending, pending_buf } = s;
    let g0 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(239));
    let g1 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(190));
    let g2 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(0));
    let g3 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(0));
    release_heap(pending_buf);
        },
    }
}
fn t6_1() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(o) => {
    let s = Deflate_1 { bi_valid: i32(16), bi_buf: u16(48879), pending: usize(2), pending_buf: o };
    loan_write(s) { |p| bi_flush_1(p) };
    let v = loan_read(s) { |p| read(p@bi_valid) };
    assert(v == i32(0));
    let b = loan_read(s) { |p| read(p@bi_buf) };
    assert(b == u16(0));
    let n = loan_read(s) { |p| read(p@pending) };
    assert(n == usize(4));
    let Deflate_1 { bi_valid, bi_buf, pending, pending_buf } = s;
    let g0 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(0))) };
    assert(g0 == u8(0));
    let g1 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(1))) };
    assert(g1 == u8(0));
    let g2 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(2))) };
    assert(g2 == u8(239));
    let g3 = loan_read(pending_buf) { |q| read(element(array_span(q), usize(3))) };
    assert(g3 == u8(190));
    release_heap(pending_buf);
        },
    }
}
fn main_1() -> unit {
    t0_1();
    t1_1();
    t2_1();
    t3_1();
    t4_1();
    t5_1();
    t6_1();
    unit
}
fn adler_join_2(a: u64, b: u64) -> u64 {
    let lo = a % u64(65521);
    let hi = b % u64(65521);
    let up = hi * u64(65536);
    lo + up
}
fn adler_tail_2(s: span<read,u8>, from: usize, a: u64, b: u64) -> u64 {
    loop (i = from, pa = a, pb = b) {
        if (i < len(s)) {
            let a0 = if (pa > u64(4294967295)) { pa % u64(65521) } else { pa };
            let b0 = if (pb > u64(4294967295)) { pb % u64(65521) } else { pb };
            let x = u64(read(element(s, i)));
            let a1 = a0 + x;
            let b1 = b0 + a1;
            continue(i + usize(1), a1, b1);
        } else {
            return adler_join_2(pa, pb);
        }
    }
}
fn adler_blocks_2(s: span<read,u8>, a: u64, b: u64) -> u64 {
    loop (i = usize(0), pa = a, pb = b) {
        if (i > len(s)) { return u64(0); } else { unit };
        let left = len(s) - i;
        if (left >= usize(16)) {
            let a0 = if (pa > u64(4294967295)) { pa % u64(65521) } else { pa };
            let b0 = if (pb > u64(4294967295)) { pb % u64(65521) } else { pb };
            let x0 = u64(read(element(s, i)));
            let a1 = a0 + x0;
            let b1 = b0 + a1;
            let at1 = i + usize(1);
            let x1 = u64(read(element(s, at1)));
            let a2 = a1 + x1;
            let b2 = b1 + a2;
            let at2 = i + usize(2);
            let x2 = u64(read(element(s, at2)));
            let a3 = a2 + x2;
            let b3 = b2 + a3;
            let at3 = i + usize(3);
            let x3 = u64(read(element(s, at3)));
            let a4 = a3 + x3;
            let b4 = b3 + a4;
            let at4 = i + usize(4);
            let x4 = u64(read(element(s, at4)));
            let a5 = a4 + x4;
            let b5 = b4 + a5;
            let at5 = i + usize(5);
            let x5 = u64(read(element(s, at5)));
            let a6 = a5 + x5;
            let b6 = b5 + a6;
            let at6 = i + usize(6);
            let x6 = u64(read(element(s, at6)));
            let a7 = a6 + x6;
            let b7 = b6 + a7;
            let at7 = i + usize(7);
            let x7 = u64(read(element(s, at7)));
            let a8 = a7 + x7;
            let b8 = b7 + a8;
            let at8 = i + usize(8);
            let x8 = u64(read(element(s, at8)));
            let a9 = a8 + x8;
            let b9 = b8 + a9;
            let at9 = i + usize(9);
            let x9 = u64(read(element(s, at9)));
            let a10 = a9 + x9;
            let b10 = b9 + a10;
            let at10 = i + usize(10);
            let x10 = u64(read(element(s, at10)));
            let a11 = a10 + x10;
            let b11 = b10 + a11;
            let at11 = i + usize(11);
            let x11 = u64(read(element(s, at11)));
            let a12 = a11 + x11;
            let b12 = b11 + a12;
            let at12 = i + usize(12);
            let x12 = u64(read(element(s, at12)));
            let a13 = a12 + x12;
            let b13 = b12 + a13;
            let at13 = i + usize(13);
            let x13 = u64(read(element(s, at13)));
            let a14 = a13 + x13;
            let b14 = b13 + a14;
            let at14 = i + usize(14);
            let x14 = u64(read(element(s, at14)));
            let a15 = a14 + x14;
            let b15 = b14 + a15;
            let at15 = i + usize(15);
            let x15 = u64(read(element(s, at15)));
            let a16 = a15 + x15;
            let b16 = b15 + a16;
            let j = i + usize(16);
            continue(j, a16, b16);
        } else { return adler_tail_2(s, i, pa, pb); }
    }
}
fn adler_some_2(s: span<read,u8>, adler: u64) -> u64 {
    let a = adler % u64(65536);
    let hi = adler >> usize(16);
    let b = hi % u64(65536);
    if (len(s) == usize(1)) {
        let x = u64(read(element(s, usize(0))));
        let a1 = a + x;
        let a2 = if (a1 >= u64(65521)) { a1 - u64(65521) } else { a1 };
        let b1 = b + a2;
        let b2 = if (b1 >= u64(65521)) { b1 - u64(65521) } else { b1 };
        let up = b2 * u64(65536);
        return a2 + up;
    } else { unit };
    if (len(s) < usize(16)) { return adler_tail_2(s, usize(0), a, b); } else { unit };
    adler_blocks_2(s, a, b)
}
fn adler32_z_2(adler: u64, buf: Option<span<read,u8>>) -> u64 {
    match buf {
        None => { u64(1) },
        Some(s) => { adler_some_2(s, adler) },
    }
}
fn adler32_2(adler: u64, buf: Option<span<read,u8>>) -> u64 {
    adler32_z_2(adler, buf)
}
fn main_2() -> unit {
    let t = Array<u8,40>{u8(3), u8(10), u8(17), u8(24), u8(31), u8(38), u8(45), u8(52), u8(59), u8(66), u8(73), u8(80), u8(87), u8(94), u8(101), u8(108), u8(115), u8(122), u8(129), u8(136), u8(143), u8(150), u8(157), u8(164), u8(171), u8(178), u8(185), u8(192), u8(199), u8(206), u8(213), u8(220), u8(227), u8(234), u8(241), u8(248), u8(255), u8(6), u8(13), u8(20)};
    let r0 = adler32_2(u64(300286872), Option<span<read,u8>>::None);
    assert(r0 == u64(1));
    let r1 = loan_read(t) { |p| adler32_2(u64(1), Option<span<read,u8>>::Some(subspan(array_span(p), usize(0), usize(40)))) };
    assert(r1 == u64(659493581));
    let r2 = loan_read(t) { |p| adler32_2(u64(1), Option<span<read,u8>>::Some(subspan(array_span(p), usize(0), usize(16)))) };
    assert(r2 == u64(339739513));
    let r3 = loan_read(t) { |p| adler32_2(u64(1), Option<span<read,u8>>::Some(subspan(array_span(p), usize(3), usize(15)))) };
    assert(r3 == u64(446628936));
    let r4 = loan_read(t) { |p| adler32_2(u64(1), Option<span<read,u8>>::Some(subspan(array_span(p), usize(3), usize(17)))) };
    assert(r4 == u64(616105297));
    let r5 = loan_read(t) { |p| adler32_2(u64(1), Option<span<read,u8>>::Some(subspan(array_span(p), usize(5), usize(1)))) };
    assert(r5 == u64(2555943));
    let r6 = loan_read(t) { |p| adler32_2(u64(300286872), Option<span<read,u8>>::Some(subspan(array_span(p), usize(2), usize(5)))) };
    assert(r6 == u64(627639347));
    let r7 = loan_read(t) { |p| adler32_2(u64(300286872), Option<span<read,u8>>::Some(subspan(array_span(p), usize(0), usize(0)))) };
    assert(r7 == u64(300286872));
    let r8 = loan_read(t) { |p| adler32_2(u64(300286872), Option<span<read,u8>>::Some(subspan(array_span(p), usize(40), usize(0)))) };
    assert(r8 == u64(300286872));
    let r9 = loan_read(t) { |p| adler32_2(u64(4294967295), Option<span<read,u8>>::Some(subspan(array_span(p), usize(0), usize(0)))) };
    assert(r9 == u64(917518));
    unit
}
fn clear_3(input: Array<u8,8>, used: usize) -> Array<u8,8> {
    let result = input;
    loan_write(result) { |root|
        let view = array_span(root);
        if (used <= len(view)) {
            loop (i = usize(0)) {
                if (i < used) {
                    store(element(view, i), u8(0));
                    continue(i + usize(1));
                } else { break unit; }
            }
        } else { unit }
    };
    result
}
fn main_3() -> unit {
    let original = Array<u8,8>{u8(1),u8(2),u8(3),u8(4),u8(5),u8(6),u8(7),u8(8)};
    let after0 = clear_3(original, usize(0));
    loan_read(after0) { |root|
        let view = array_span(root);
        let v0 = read(element(view, usize(0)));
        assert(v0 == u8(1));
        let v1 = read(element(view, usize(1)));
        assert(v1 == u8(2));
        let v2 = read(element(view, usize(2)));
        assert(v2 == u8(3));
        let v3 = read(element(view, usize(3)));
        assert(v3 == u8(4));
        let v4 = read(element(view, usize(4)));
        assert(v4 == u8(5));
        let v5 = read(element(view, usize(5)));
        assert(v5 == u8(6));
        let v6 = read(element(view, usize(6)));
        assert(v6 == u8(7));
        let v7 = read(element(view, usize(7)));
        assert(v7 == u8(8));
        unit
    };
    let after1 = clear_3(original, usize(1));
    loan_read(after1) { |root|
        let view = array_span(root);
        let v0 = read(element(view, usize(0)));
        assert(v0 == u8(0));
        let v1 = read(element(view, usize(1)));
        assert(v1 == u8(2));
        let v2 = read(element(view, usize(2)));
        assert(v2 == u8(3));
        let v3 = read(element(view, usize(3)));
        assert(v3 == u8(4));
        let v4 = read(element(view, usize(4)));
        assert(v4 == u8(5));
        let v5 = read(element(view, usize(5)));
        assert(v5 == u8(6));
        let v6 = read(element(view, usize(6)));
        assert(v6 == u8(7));
        let v7 = read(element(view, usize(7)));
        assert(v7 == u8(8));
        unit
    };
    let after3 = clear_3(original, usize(3));
    loan_read(after3) { |root|
        let view = array_span(root);
        let v0 = read(element(view, usize(0)));
        assert(v0 == u8(0));
        let v1 = read(element(view, usize(1)));
        assert(v1 == u8(0));
        let v2 = read(element(view, usize(2)));
        assert(v2 == u8(0));
        let v3 = read(element(view, usize(3)));
        assert(v3 == u8(4));
        let v4 = read(element(view, usize(4)));
        assert(v4 == u8(5));
        let v5 = read(element(view, usize(5)));
        assert(v5 == u8(6));
        let v6 = read(element(view, usize(6)));
        assert(v6 == u8(7));
        let v7 = read(element(view, usize(7)));
        assert(v7 == u8(8));
        unit
    };
    let after8 = clear_3(original, usize(8));
    loan_read(after8) { |root|
        let view = array_span(root);
        let v0 = read(element(view, usize(0)));
        assert(v0 == u8(0));
        let v1 = read(element(view, usize(1)));
        assert(v1 == u8(0));
        let v2 = read(element(view, usize(2)));
        assert(v2 == u8(0));
        let v3 = read(element(view, usize(3)));
        assert(v3 == u8(0));
        let v4 = read(element(view, usize(4)));
        assert(v4 == u8(0));
        let v5 = read(element(view, usize(5)));
        assert(v5 == u8(0));
        let v6 = read(element(view, usize(6)));
        assert(v6 == u8(0));
        let v7 = read(element(view, usize(7)));
        assert(v7 == u8(0));
        unit
    };
    let after9 = clear_3(original, usize(9));
    loan_read(after9) { |root|
        let view = array_span(root);
        let v0 = read(element(view, usize(0)));
        assert(v0 == u8(1));
        let v1 = read(element(view, usize(1)));
        assert(v1 == u8(2));
        let v2 = read(element(view, usize(2)));
        assert(v2 == u8(3));
        let v3 = read(element(view, usize(3)));
        assert(v3 == u8(4));
        let v4 = read(element(view, usize(4)));
        assert(v4 == u8(5));
        let v5 = read(element(view, usize(5)));
        assert(v5 == u8(6));
        let v6 = read(element(view, usize(6)));
        assert(v6 == u8(7));
        let v7 = read(element(view, usize(7)));
        assert(v7 == u8(8));
        unit
    };
    loan_read(original) { |root|
        let view = array_span(root);
        let v0 = read(element(view, usize(0)));
        assert(v0 == u8(1));
        let v1 = read(element(view, usize(1)));
        assert(v1 == u8(2));
        let v2 = read(element(view, usize(2)));
        assert(v2 == u8(3));
        let v3 = read(element(view, usize(3)));
        assert(v3 == u8(4));
        let v4 = read(element(view, usize(4)));
        assert(v4 == u8(5));
        let v5 = read(element(view, usize(5)));
        assert(v5 == u8(6));
        let v6 = read(element(view, usize(6)));
        assert(v6 == u8(7));
        let v7 = read(element(view, usize(7)));
        assert(v7 == u8(8));
        unit
    };
    unit
}
struct Node_4 { next: Option<ptr<Node_4>>, prev: Option<ptr<Node_4>>, payload: u8 }
fn insque_4(e: ptr<Node_4>, pred: Option<ptr<Node_4>>, s: ref<read,LifetimeDomain>) -> unit {
    match pred {
        None => {
            let w = ref_from_ptr(write, e, s);
            let o1 = replace(w@prev, Option<ptr<Node_4>>::None);
            let o2 = replace(w@next, Option<ptr<Node_4>>::None);
            unit
        },
        Some(p) => {
            let wp = ref_from_ptr(write, p, s);
            let we = ref_from_ptr(write, e, s);
            let o1 = replace(we@next, read(wp@next));
            let o2 = replace(we@prev, Option<ptr<Node_4>>::Some(p));
            let o3 = replace(wp@next, Option<ptr<Node_4>>::Some(e));
            match read(we@next) {
                None => { unit },
                Some(n) => {
                    let wn = ref_from_ptr(write, n, s);
                    let o4 = replace(wn@prev, Option<ptr<Node_4>>::Some(e));
                    unit
                },
            }
        },
    }
}
fn remque_4(e: ptr<Node_4>, s: ref<read,LifetimeDomain>) -> unit {
    let r = ref_from_ptr(read, e, s);
    let next = read(r@next);
    let prev = read(r@prev);
    match next {
        None => { unit },
        Some(n) => {
            let wn = ref_from_ptr(write, n, s);
            let o1 = replace(wn@prev, prev);
            unit
        },
    };
    match prev {
        None => { unit },
        Some(p) => {
            let wp = ref_from_ptr(write, p, s);
            let o2 = replace(wp@next, next);
            unit
        },
    }
}
fn main_4() -> unit {
    match try_allocate_one<Node_4>() {
        None => { unit },
        Some(grant_a) => {
            let life = lifetime_domain();
            let OneBacking { allocation, raw } = grant_a;
            let allocation_a = allocation;
            let empty_a = into_slot<Node_4>(raw);
            let a = loan_read(life) { |s|
                initialize(empty_a, Node_4 { next: Option<ptr<Node_4>>::None, prev: Option<ptr<Node_4>>::None, payload: u8(1) }, s)
            };
            match try_allocate_one<Node_4>() {
                None => {
                    let vacant_a = loan_exclusive_read(life) { |ending| destroy(a, ending) };
                    let full_a = erase_slot<Node_4>(vacant_a);
                    deallocate(allocation_a, full_a);
                    finalize_domain(life);
                    unit
                },
                Some(grant_b) => {
                    let OneBacking { allocation, raw } = grant_b;
                    let allocation_b = allocation;
                    let empty_b = into_slot<Node_4>(raw);
                    let b = loan_read(life) { |s|
                        initialize(empty_b, Node_4 { next: Option<ptr<Node_4>>::None, prev: Option<ptr<Node_4>>::None, payload: u8(2) }, s)
                    };
                    match try_allocate_one<Node_4>() {
                        None => {
                            let vacant_b = loan_exclusive_read(life) { |ending| destroy(b, ending) };
                            let full_b = erase_slot<Node_4>(vacant_b);
                            deallocate(allocation_b, full_b);
                            let vacant_a = loan_exclusive_read(life) { |ending| destroy(a, ending) };
                            let full_a = erase_slot<Node_4>(vacant_a);
                            deallocate(allocation_a, full_a);
                            finalize_domain(life);
                            unit
                        },
                        Some(grant_c) => {
                            let OneBacking { allocation, raw } = grant_c;
                            let allocation_c = allocation;
                            let empty_c = into_slot<Node_4>(raw);
                            let c = loan_read(life) { |s|
                                initialize(empty_c, Node_4 { next: Option<ptr<Node_4>>::None, prev: Option<ptr<Node_4>>::None, payload: u8(3) }, s)
                            };
                            let i = loan_read(life) { |s| insque_4(a, Option<ptr<Node_4>>::None, s) };
                            let j = loan_read(life) { |s| insque_4(c, Option<ptr<Node_4>>::Some(a), s) };
                            let k = loan_read(life) { |s| insque_4(b, Option<ptr<Node_4>>::Some(a), s) };
                            let ab_link = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@next) };
                            let ab_seen = match ab_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            assert(ab_seen == u8(2));
                            let bc_link = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@next) };
                            let bc_seen = match bc_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            assert(bc_seen == u8(3));
                            let cb_link = loan_read(life) { |s| let r = ref_from_ptr(read, c, s); read(r@prev) };
                            let cb_seen = match cb_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            assert(cb_seen == u8(2));
                            let ba_link = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@prev) };
                            let ba_seen = match ba_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            assert(ba_seen == u8(1));
                            let r = loan_read(life) { |s| remque_4(b, s) };
                            let vacant_b = loan_exclusive_read(life) { |ending| destroy(b, ending) };
                            let full_b = erase_slot<Node_4>(vacant_b);
                            deallocate(allocation_b, full_b);
                            let ac_link = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@next) };
                            let ac_seen = match ac_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            assert(ac_seen == u8(3));
                            let ca_link = loan_read(life) { |s| let r = ref_from_ptr(read, c, s); read(r@prev) };
                            let ca_seen = match ca_link {
                                None => { u8(0) },
                                Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } },
                            };
                            assert(ca_seen == u8(1));
                            let vacant_c = loan_exclusive_read(life) { |ending| destroy(c, ending) };
                            let full_c = erase_slot<Node_4>(vacant_c);
                            deallocate(allocation_c, full_c);
                            let vacant_a = loan_exclusive_read(life) { |ending| destroy(a, ending) };
                            let full_a = erase_slot<Node_4>(vacant_a);
                            deallocate(allocation_a, full_a);
                            finalize_domain(life);
                            unit
                        },
                    }
                },
            }
        },
    }
}
struct Node_5 { next: Option<ptr<Node_5>>, prev: Option<ptr<Node_5>>, payload: u8 }
fn insert_after_5(node: ptr<Node_5>, place: ptr<Node_5>, stable: ref<read,LifetimeDomain>) -> unit {
    let target = ref_from_ptr(write, node, stable);
    let before = ref_from_ptr(write, place, stable);
    let after = read(before@next);
    let old_next = replace(target@next, after);
    let old_prev = replace(target@prev, Option<ptr<Node_5>>::Some(place));
    let old_link = replace(before@next, Option<ptr<Node_5>>::Some(node));
    match after {
        None => { unit },
        Some(found) => {
            let link = ref_from_ptr(write, found, stable);
            let old = replace(link@prev, Option<ptr<Node_5>>::Some(node));
            unit
        },
    }
}
fn remove_5(node: ptr<Node_5>, stable: ref<read,LifetimeDomain>) -> unit {
    let target = ref_from_ptr(read, node, stable);
    let after = read(target@next);
    let before = read(target@prev);
    match after {
        None => { unit },
        Some(found) => {
            let link = ref_from_ptr(write, found, stable);
            let old = replace(link@prev, before);
            unit
        },
    };
    match before {
        None => { unit },
        Some(found) => {
            let link = ref_from_ptr(write, found, stable);
            let old = replace(link@next, after);
            unit
        },
    }
}
fn next_payload_5(node: ptr<Node_5>, stable: ref<read,LifetimeDomain>) -> u8 {
    let target = ref_from_ptr(read, node, stable);
    match read(target@next) {
        None => { u8(0) },
        Some(found) => {
            let link = ref_from_ptr(read, found, stable);
            read(link@payload)
        },
    }
}
fn chance_5() -> bool {
    match try_allocate_one<u8>() {
        None => { false },
        Some(bundle) => {
            let OneBacking { allocation, raw } = bundle;
            deallocate(allocation, raw);
            true
        },
    }
}
fn main_5() -> unit {
    let pick = chance_5();
    match try_allocate_one<Node_5>() {
        None => { unit },
        Some(first) => {
            let shared = lifetime_domain();
            let OneBacking { allocation, raw } = first;
            let head_allocation = allocation;
            let head_slot = into_slot<Node_5>(raw);
            let head = loan_read(shared) { |stable|
                initialize(head_slot, Node_5 { next: Option<ptr<Node_5>>::None, prev: Option<ptr<Node_5>>::None, payload: u8(1) }, stable)
            };
            match try_allocate_one<Node_5>() {
                None => { unit },
                Some(second) => {
                    let OneBacking { allocation, raw } = second;
                    let tail_allocation = allocation;
                    let tail_slot = into_slot<Node_5>(raw);
                    let tail = loan_read(shared) { |stable|
                        initialize(tail_slot, Node_5 { next: Option<ptr<Node_5>>::None, prev: Option<ptr<Node_5>>::None, payload: u8(3) }, stable)
                    };
                    let linked = loan_read(shared) { |stable| insert_after_5(tail, head, stable) };
                    match try_allocate_one<Node_5>() {
                        None => { unit },
                        Some(third) => {
                            let OneBacking { allocation, raw } = third;
                            let node_slot = into_slot<Node_5>(raw);
                            let node = loan_read(shared) { |stable|
                                initialize(node_slot, Node_5 { next: Option<ptr<Node_5>>::None, prev: Option<ptr<Node_5>>::None, payload: u8(2) }, stable)
                            };
                            if (pick) {
                                loan_read(shared) { |stable| insert_after_5(node, head, stable) }
                            } else {
                                unit
                            };
                            let seen = loan_read(shared) { |stable| next_payload_5(head, stable) };
                            let expected = if (pick) { u8(2) } else { u8(3) };
                            assert(seen == expected);
                            let removed = loan_read(shared) { |stable| remove_5(node, stable) };
                            let empty = loan_exclusive_read(shared) { |ending| destroy(node, ending) };
                            deallocate(allocation, erase_slot<Node_5>(empty));
                            let left = loan_read(shared) { |stable| next_payload_5(head, stable) };
                            assert(left == u8(3));
                            unit
                        },
                    };
                    let rest = loan_read(shared) { |stable| next_payload_5(head, stable) };
                    assert(rest == u8(3));
                    let tail_empty = loan_exclusive_read(shared) { |ending| destroy(tail, ending) };
                    deallocate(tail_allocation, erase_slot<Node_5>(tail_empty));
                    unit
                },
            };
            let head_empty = loan_exclusive_read(shared) { |ending| destroy(head, ending) };
            deallocate(head_allocation, erase_slot<Node_5>(head_empty));
            finalize_domain(shared);
            unit
        },
    }
}
fn main() -> unit { main_0(); main_1(); main_2(); main_3(); main_4(); main_5(); unit }
