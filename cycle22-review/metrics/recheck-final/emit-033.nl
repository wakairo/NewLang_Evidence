struct Buf { data: HeapArray<u8>, used: usize, marks: usize }
struct Row { key: u8, count: usize }
struct Desk { left: Buf, right: Buf, rows: HeapArray<Row>, held: usize, moves: usize }
fn f0(s: span<read,u8>, v: usize) -> usize {
    loop (i = usize(0), c = usize(0)) {
        if (i >= len(s)) { break c; } else { unit };
        if (usize(read(element(s, i))) == v && c < usize(9000)) { continue(i + usize(1), c + usize(1)); } else { continue(i + usize(1), c); }
    }
}
fn f1(b: ref<write,Buf>) -> unit {
    let z = array_span(b@data);
    loop (i = usize(0)) {
        if (i >= len(z)) { break unit; } else { unit };
        store(element(z, i), read(element(z, i)));
        continue(i + usize(1));
    }
}
fn f2(d: ref<write,Desk>, v: usize) -> bool {
    let h = read(d@held);
    let z = array_span(d@rows);
    if (h >= len(z)) { return false; } else { unit };
    store(element(z, h), Row { key: u8(v % usize(9)), count: usize(1) });
    store(d@held, h + usize(1));
    true
}
fn f3(b: ref<write,Buf>, v: usize) -> bool {
    let u = read(b@used);
    let z = array_span(b@data);
    if (u < len(z)) { store(element(z, u), u8(v % usize(200))); store(b@used, u + usize(1)); true } else { false }
}
fn f4(b: ref<read,Buf>, i: usize) -> usize {
    let z = array_span(b@data);
    if (i < len(z)) { usize(read(element(z, i))) } else { usize(0) }
}
fn f5(s: span<read,u8>, v: usize) -> usize {
    loop (i = usize(0), c = usize(0)) {
        if (i >= len(s)) { break c; } else { unit };
        if (usize(read(element(s, i))) == v && c < usize(9000)) { continue(i + usize(1), c + usize(1)); } else { continue(i + usize(1), c); }
    }
}
fn f6(d: ref<write,Desk>, v: usize) -> bool {
    let h = read(d@held);
    let z = array_span(d@rows);
    if (h >= len(z)) { return false; } else { unit };
    store(element(z, h), Row { key: u8(v % usize(9)), count: usize(1) });
    store(d@held, h + usize(1));
    true
}
fn f7(b: ref<write,Buf>, a: usize) -> bool {
    match try_heap_array<u8>(usize(1)) {
        None => { false },
        Some(n) => { let o = replace(b@data, n); release_heap(o); store(b@used, usize(0)); true },
    }
}
fn f8(b: ref<write,Buf>, a: usize) -> bool {
    match try_heap_array<u8>(usize(2)) {
        None => { false },
        Some(n) => { let o = replace(b@data, n); release_heap(o); store(b@used, usize(0)); true },
    }
}
fn f9(x: usize, y: usize) -> usize {
    if (x < y) { x } else { y }
}
fn f10(d: ref<write,Desk>) -> unit {
    store(d@moves, read(d@held) / usize(2));
}
fn f11(b: ref<read,Buf>, i: usize) -> usize {
    let z = array_span(b@data);
    if (i < len(z)) { usize(read(element(z, i))) } else { usize(0) }
}
fn f12(d: ref<write,Desk>, v: usize) -> bool {
    let h = read(d@held);
    let z = array_span(d@rows);
    if (h >= len(z)) { return false; } else { unit };
    store(element(z, h), Row { key: u8(v % usize(9)), count: usize(1) });
    store(d@held, h + usize(1));
    true
}
fn f13(s: span<read,u8>, v: usize) -> usize {
    loop (i = usize(0), c = usize(0)) {
        if (i >= len(s)) { break c; } else { unit };
        if (usize(read(element(s, i))) == v && c < usize(9000)) { continue(i + usize(1), c + usize(1)); } else { continue(i + usize(1), c); }
    }
}
fn f14(d: ref<write,Desk>, v: usize) -> bool {
    let h = read(d@held);
    let z = array_span(d@rows);
    if (h >= len(z)) { return false; } else { unit };
    store(element(z, h), Row { key: u8(v % usize(9)), count: usize(1) });
    store(d@held, h + usize(1));
    true
}
fn f15(b: ref<write,Buf>, a: usize) -> usize {
    let n3 = a;
    if (n3 < len(array_span(b@data))) {
        let r1 = f4(b, a);
        let r2 = f11(b, usize(5));
        store(element(array_span(b@data), n3), u8(5));
    } else { unit };
    let n11 = read(b@used);
    if (n11 < len(array_span(b@data)) && n11 > usize(0)) {
        f1(b);
        let r10 = f0(array_span(b@data), a);
        store(b@marks, usize(read(element(array_span(b@data), read(b@used) - usize(1)))));
    } else { unit };
    let r13 = f8(b, a);
    let r14 = f8(b, a);
    usize(1)
}
fn f16(d: ref<write,Desk>, a: usize) -> usize {
    let l = d@left;
    let g = d@right;
    f10(d);
    {
        let z18 = array_span(l@data);
        if (a < len(z18)) {
        let r16 = f9(a, a);
        store(element(z18, a), u8(1));
        } else { unit };
    };
    let r19 = f4(g, usize(0));
    r19
}
fn f17(b: ref<write,Buf>, a: usize) -> usize {
    let r20 = f7(b, a);
    {
        let z28 = array_span(b@data);
        if (usize(1) < len(z28)) {
        let r26 = f9(usize(2), a);
        store(element(z28, usize(1)), u8(0));
        } else { unit };
    };
    usize(3)
}
fn f18(b: ref<write,Buf>, a: usize) -> usize {
    let n31 = a;
    if (n31 < len(array_span(b@data))) {
        let r29 = f0(array_span(b@data), a);
        let r30 = f11(b, a);
        store(element(array_span(b@data), n31), u8(9));
    } else { unit };
    if (read(b@used) < len(array_span(b@data))) {
        let r37 = f5(array_span(b@data), a);
        store(element(array_span(b@data), read(b@used)), u8(9));
    } else { unit };
    usize(5)
}
fn f19(b: ref<write,Buf>, c: ref<write,Buf>, a: usize) -> usize {
    let r40 = f3(c, a);
    let r41 = f3(b, a);
    let r42 = f9(a, a);
    let n45 = read(c@used);
    if (n45 < len(array_span(c@data)) && n45 > usize(0)) {
        let r43 = f4(b, r42);
        let r44 = f9(usize(5), usize(3));
        store(c@marks, usize(read(element(array_span(c@data), read(c@used) - usize(1)))));
    } else { unit };
    if (read(c@used) < len(array_span(c@data))) {
        let r50 = f13(array_span(c@data), usize(0));
        store(element(array_span(c@data), read(c@used)), u8(4));
    } else { unit };
    a
}
fn f20(b: ref<write,Buf>, a: usize) -> usize {
    let n57 = read(b@used);
    if (n57 < len(array_span(b@data)) && n57 > usize(0)) {
        let r56 = f9(a, a);
        store(b@marks, usize(read(element(array_span(b@data), read(b@used) - usize(1)))));
    } else { unit };
    {
        let z65 = array_span(b@data);
        if (a < len(z65)) {
        let r62 = f11(b, a);
        f1(b);
        store(element(z65, a), u8(7));
        } else { unit };
    };
    a
}
fn f21(d: ref<write,Desk>, a: usize) -> usize {
    let l = d@left;
    let g = d@right;
    if (read(l@used) < len(array_span(l@data))) {
        let r66 = f6(d, a);
        let r67 = f18(g, a);
        let r68 = f13(array_span(g@data), a);
        store(element(array_span(l@data), read(l@used)), u8(1));
    } else { unit };
    let n73 = a;
    if (n73 < len(array_span(l@data))) {
        let r71 = f9(a, usize(2));
        let r72 = f3(l, a);
        store(element(array_span(l@data), n73), u8(7));
    } else { unit };
    let r75 = f15(l, a);
    let n79 = a;
    if (n79 < len(array_span(l@data))) {
        let r76 = f20(g, usize(5));
        let r77 = f19(g, l, usize(2));
        let r78 = f6(d, r76);
        store(element(array_span(l@data), n79), u8(0));
    } else { unit };
    {
        let z83 = array_span(l@data);
        if (a < len(z83)) {
        let r81 = f6(d, r75);
        store(element(z83, a), u8(6));
        } else { unit };
    };
    r75
}
fn f22(d: ref<write,Desk>, a: usize) -> usize {
    let l = d@left;
    let g = d@right;
    if (read(d@held) < len(array_span(d@rows))) {
        f1(g);
        let e = element(array_span(d@rows), read(d@held));
        store(e@key, u8(7));
    } else { unit };
    if (read(g@used) < len(array_span(g@data))) {
        f10(d);
        store(element(array_span(g@data), read(g@used)), u8(1));
    } else { unit };
    if (read(g@used) < len(array_span(g@data))) {
        let r92 = f18(l, usize(3));
        store(element(array_span(g@data), read(g@used)), u8(9));
    } else { unit };
    let q98 = if (read(l@marks) != usize(0)) {
        let r95 = f16(d, a);
        a / read(l@marks)
    } else { usize(0) };
    let r99 = f21(d, a);
    q98
}
export(c) fn go(a: usize) -> usize {
    match try_heap_array<u8>(usize(1)) { None => { usize(0) }, Some(p) => {
    match try_heap_array<u8>(usize(2)) { None => { release_heap(p); usize(0) }, Some(q) => {
    match try_heap_array<Row>(usize(2)) { None => { release_heap(p); release_heap(q); usize(0) }, Some(rows) => {
        let k = Desk { left: Buf { data: p, used: usize(2), marks: usize(0) }, right: Buf { data: q, used: usize(1), marks: usize(3) }, rows: rows, held: usize(1), moves: usize(0) };
        let v = loan_write(k) { |w| let v0 = f22(w, a); let v1 = f22(w, v0 / usize(2)); v1 };
        let Desk { left, right, rows: t, held, moves } = k;
        let Buf { data: d1, used: u1, marks: m1 } = left;
        let Buf { data: d2, used: u2, marks: m2 } = right;
        release_heap(d1); release_heap(d2); release_heap(t);
        v
    }, } }, } }, }
}
