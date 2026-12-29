struct Buf { data: HeapArray<u8>, used: usize, marks: usize }
struct Row { key: u8, count: usize }
struct Desk { left: Buf, right: Buf, rows: HeapArray<Row>, held: usize, moves: usize }
fn f0(b: ref<write,Buf>) -> unit {
    let z = array_span(b@data);
    loop (i = usize(0)) {
        if (i >= len(z)) { break unit; } else { unit };
        store(element(z, i), read(element(z, i)));
        continue(i + usize(1));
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
fn f2(b: ref<write,Buf>, v: usize) -> bool {
    let u = read(b@used);
    let z = array_span(b@data);
    if (u < len(z)) { store(element(z, u), u8(v % usize(200))); store(b@used, u + usize(1)); true } else { false }
}
fn f3(d: ref<write,Desk>) -> unit {
    store(d@held, usize(0));
}
fn f4(b: ref<write,Buf>) -> unit {
    store(b@used, usize(0));
}
fn f5(b: ref<write,Buf>) -> unit {
    let z = array_span(b@data);
    loop (i = usize(0)) {
        if (i >= len(z)) { break unit; } else { unit };
        store(element(z, i), read(element(z, i)));
        continue(i + usize(1));
    }
}
fn f6(d: ref<read,Desk>, i: usize) -> usize {
    let z = array_span(d@rows);
    if (i >= len(z)) { return usize(0); } else { unit };
    let e = element(z, i);
    read(e@count)
}
fn f7(b: ref<write,Buf>, v: usize) -> bool {
    let u = read(b@used);
    let z = array_span(b@data);
    if (u < len(z)) { store(element(z, u), u8(v % usize(200))); store(b@used, u + usize(1)); true } else { false }
}
fn f8(d: ref<read,Desk>, i: usize) -> usize {
    let z = array_span(d@rows);
    if (i >= len(z)) { return usize(0); } else { unit };
    let e = element(z, i);
    read(e@count)
}
fn f9(s: span<read,u8>, v: usize) -> usize {
    loop (i = usize(0), c = usize(0)) {
        if (i >= len(s)) { break c; } else { unit };
        if (usize(read(element(s, i))) == v && c < usize(9000)) { continue(i + usize(1), c + usize(1)); } else { continue(i + usize(1), c); }
    }
}
fn f10(d: ref<write,Desk>, i: usize) -> unit {
    let z = array_span(d@rows);
    if (i >= len(z)) { return unit; } else { unit };
    let e = element(z, i);
    let c = read(e@count);
    if (c < usize(90)) { store(e@count, c + usize(1)); } else { unit };
}
fn f11(b: ref<write,Buf>, a: usize) -> bool {
    match try_heap_array<u8>(usize(1)) {
        None => { false },
        Some(n) => { let o = replace(b@data, n); release_heap(o); store(b@used, usize(0)); true },
    }
}
fn f12(d: ref<write,Desk>, a: usize) -> usize {
    let l = d@left;
    let g = d@right;
    let r1 = f2(g, a);
    if (read(g@used) < len(array_span(g@data))) {
        let r2 = f6(d, a);
        f1(g);
        let r4 = f7(l, usize(5));
        store(element(array_span(g@data), read(g@used)), u8(9));
    } else { unit };
    let n8 = a;
    if (n8 < len(array_span(g@data))) {
        let r7 = f7(l, usize(5));
        store(element(array_span(g@data), n8), u8(6));
    } else { unit };
    f3(d);
    a
}
fn f13(d: ref<write,Desk>, a: usize) -> usize {
    let l = d@left;
    let g = d@right;
    {
        let z14 = array_span(l@data);
        if (a < len(z14)) {
        let r11 = f12(d, a);
        let r12 = f9(array_span(l@data), usize(0));
        store(element(z14, a), u8(9));
        } else { unit };
    };
    f0(g);
    a
}
fn f14(d: ref<write,Desk>, a: usize) -> usize {
    let l = d@left;
    let g = d@right;
    if (read(d@held) < len(array_span(d@rows))) {
        let r16 = f11(g, usize(5));
        let e = element(array_span(d@rows), read(d@held));
        store(e@key, u8(4));
    } else { unit };
    let n20 = a;
    if (n20 < len(array_span(g@data))) {
        f10(d, a);
        store(element(array_span(g@data), n20), u8(9));
    } else { unit };
    let r22 = f12(d, a);
    let r23 = f6(d, usize(0));
    {
        let z27 = array_span(l@data);
        if (usize(0) < len(z27)) {
        f4(g);
        f3(d);
        store(element(z27, usize(0)), u8(8));
        } else { unit };
    };
    a
}
fn f15(b: ref<write,Buf>, c: ref<write,Buf>, a: usize) -> usize {
    let r28 = f2(c, a);
    {
        let z31 = array_span(c@data);
        if (a < len(z31)) {
        f0(b);
        store(element(z31, a), u8(3));
        } else { unit };
    };
    let n37 = read(c@used);
    if (n37 < len(array_span(c@data)) && n37 > usize(0)) {
        f5(b);
        store(c@marks, usize(read(element(array_span(c@data), read(c@used) - usize(1)))));
    } else { unit };
    a
}
fn f16(d: ref<write,Desk>, a: usize) -> usize {
    let l = d@left;
    let g = d@right;
    let n42 = read(g@used);
    if (n42 < len(array_span(g@data)) && n42 > usize(0)) {
        f3(d);
        let r40 = f11(l, usize(5));
        f1(g);
        store(g@marks, usize(read(element(array_span(g@data), read(g@used) - usize(1)))));
    } else { unit };
    let q49 = if (read(l@marks) != usize(0)) {
        let r44 = f12(d, a);
        let r45 = f11(l, r44);
        let r46 = f13(d, usize(0));
        a % read(l@marks)
    } else { usize(0) };
    let n58 = read(g@used);
    if (n58 < len(array_span(g@data)) && n58 > usize(0)) {
        let r57 = f8(d, a);
        store(g@marks, usize(read(element(array_span(g@data), read(g@used) - usize(1)))));
    } else { unit };
    let n61 = read(g@used);
    if (n61 < len(array_span(g@data)) && n61 > usize(0)) {
        let r60 = f6(d, usize(1));
        store(g@marks, usize(read(element(array_span(g@data), read(g@used) - usize(1)))));
    } else { unit };
    let n68 = a;
    if (n68 < len(array_span(l@data))) {
        let r65 = f8(d, q49);
        let r66 = f6(d, r65);
        f5(l);
        store(element(array_span(l@data), n68), u8(1));
    } else { unit };
    q49
}
fn f17(b: ref<write,Buf>, c: ref<write,Buf>, a: usize) -> usize {
    let n72 = a;
    if (n72 < len(array_span(b@data))) {
        f4(c);
        let r71 = f9(array_span(b@data), usize(5));
        store(element(array_span(b@data), n72), u8(2));
    } else { unit };
    let n77 = a;
    if (n77 < len(array_span(c@data))) {
        f1(b);
        let r75 = f7(c, a);
        let r76 = f15(b, c, a);
        store(element(array_span(c@data), n77), u8(8));
    } else { unit };
    f0(c);
    let r80 = f15(c, b, a);
    let q84 = if (read(c@marks) != usize(0)) {
        let r81 = f11(b, r80);
        a / read(c@marks)
    } else { usize(0) };
    usize(3)
}
fn f18(b: ref<write,Buf>, c: ref<write,Buf>, a: usize) -> usize {
    let r85 = f15(b, c, a);
    let n88 = usize(3);
    if (n88 < len(array_span(c@data))) {
        let r86 = f7(b, r85);
        let r87 = f17(b, c, a);
        store(element(array_span(c@data), n88), u8(5));
    } else { unit };
    {
        let z102 = array_span(b@data);
        if (usize(2) < len(z102)) {
        let r99 = f15(b, c, r85);
        f4(b);
        store(element(z102, usize(2)), u8(2));
        } else { unit };
    };
    let r103 = f2(b, usize(1));
    a
}
fn f19(d: ref<write,Desk>, a: usize) -> usize {
    let l = d@left;
    let g = d@right;
    let r104 = f14(d, a);
    let r105 = f9(array_span(l@data), usize(2));
    let n111 = read(l@used);
    if (n111 < len(array_span(l@data)) && n111 > usize(0)) {
        let r110 = f6(d, r105);
        store(l@marks, usize(read(element(array_span(l@data), read(l@used) - usize(1)))));
    } else { unit };
    let r113 = f18(l, g, a);
    if (read(l@used) < len(array_span(l@data))) {
        let r114 = f9(array_span(l@data), r104);
        f0(l);
        store(element(array_span(l@data), read(l@used)), u8(1));
    } else { unit };
    r105
}
fn f20(d: ref<write,Desk>, a: usize) -> usize {
    let l = d@left;
    let g = d@right;
    let n120 = read(g@used);
    if (n120 < len(array_span(g@data)) && n120 > usize(0)) {
        f3(d);
        store(g@marks, usize(read(element(array_span(g@data), read(g@used) - usize(1)))));
    } else { unit };
    let q125 = if (read(l@marks) != usize(0)) {
        f4(g);
        usize(3) / read(l@marks)
    } else { usize(0) };
    let q131 = if (read(l@marks) != usize(0)) {
        f0(g);
        q125 / read(l@marks)
    } else { usize(0) };
    let n135 = read(l@used);
    if (n135 < len(array_span(l@data)) && n135 > usize(0)) {
        f0(l);
        let r133 = f8(d, q131);
        f1(l);
        store(l@marks, usize(read(element(array_span(l@data), read(l@used) - usize(1)))));
    } else { unit };
    if (read(d@held) < len(array_span(d@rows))) {
        let r137 = f6(d, a);
        let e = element(array_span(d@rows), read(d@held));
        store(e@key, u8(0));
    } else { unit };
    q131
}
fn f21(b: ref<write,Buf>, a: usize) -> usize {
    let n142 = a;
    if (n142 < len(array_span(b@data))) {
        f1(b);
        f4(b);
        store(element(array_span(b@data), n142), u8(1));
    } else { unit };
    let r144 = f2(b, usize(1));
    f0(b);
    let q150 = if (read(b@marks) != usize(0)) {
        let r146 = f7(b, a);
        f1(b);
        a / read(b@marks)
    } else { usize(0) };
    let r151 = f7(b, a);
    usize(5)
}
fn f22(b: ref<write,Buf>, a: usize) -> usize {
    if (read(b@used) < len(array_span(b@data))) {
        f5(b);
        store(element(array_span(b@data), read(b@used)), u8(0));
    } else { unit };
    let n156 = a;
    if (n156 < len(array_span(b@data))) {
        f0(b);
        store(element(array_span(b@data), n156), u8(4));
    } else { unit };
    a
}
fn f23(d: ref<write,Desk>, a: usize) -> usize {
    let l = d@left;
    let g = d@right;
    f5(g);
    if (read(l@used) < len(array_span(l@data))) {
        let r159 = f15(l, g, a);
        store(element(array_span(l@data), read(l@used)), u8(2));
    } else { unit };
    let n163 = read(g@used);
    if (n163 < len(array_span(g@data)) && n163 > usize(0)) {
        let r162 = f7(l, usize(2));
        store(g@marks, usize(read(element(array_span(g@data), read(g@used) - usize(1)))));
    } else { unit };
    a
}
fn f24(d: ref<write,Desk>, a: usize) -> usize {
    let l = d@left;
    let g = d@right;
    if (read(d@held) < len(array_span(d@rows))) {
        let r168 = f18(l, g, usize(0));
        let e = element(array_span(d@rows), read(d@held));
        store(e@key, u8(2));
    } else { unit };
    {
        let z174 = array_span(l@data);
        if (a < len(z174)) {
        let r171 = f6(d, a);
        f5(l);
        store(element(z174, a), u8(2));
        } else { unit };
    };
    let n178 = a;
    if (n178 < len(array_span(g@data))) {
        let r176 = f23(d, a);
        let r177 = f23(d, a);
        store(element(array_span(g@data), n178), u8(9));
    } else { unit };
    {
        let z184 = array_span(g@data);
        if (a < len(z184)) {
        let r180 = f11(l, a);
        let r181 = f21(l, a);
        let r182 = f16(d, usize(3));
        store(element(z184, a), u8(7));
        } else { unit };
    };
    a
}
export(c) fn go(a: usize) -> usize {
    match try_heap_array<u8>(usize(3)) { None => { usize(0) }, Some(p) => {
    match try_heap_array<u8>(usize(1)) { None => { release_heap(p); usize(0) }, Some(q) => {
    match try_heap_array<Row>(usize(5)) { None => { release_heap(p); release_heap(q); usize(0) }, Some(rows) => {
        let k = Desk { left: Buf { data: p, used: usize(2), marks: usize(1) }, right: Buf { data: q, used: usize(1), marks: usize(3) }, rows: rows, held: usize(1), moves: usize(0) };
        let v = loan_write(k) { |w| let v0 = f24(w, a); let v1 = f24(w, v0 / usize(2)); v1 };
        let Desk { left, right, rows: t, held, moves } = k;
        let Buf { data: d1, used: u1, marks: m1 } = left;
        let Buf { data: d2, used: u2, marks: m2 } = right;
        release_heap(d1); release_heap(d2); release_heap(t);
        v
    }, } }, } }, }
}
