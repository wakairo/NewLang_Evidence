sum Event { K0(usize), }
struct Record { used: usize, errors: usize, width: usize, last: u8 }
sum Class { Digit(usize), Letter, Space, Other(u8), }
fn find(s: span<read,u8>, from: usize, what: u8) -> Option<usize> {
    loop (i = from) {
        if (i >= len(s)) { return Option<usize>::None; } else { unit };
        if (read(element(s, i)) == what) { return Option<usize>::Some(i); } else { unit };
        continue(i + usize(1));
    }
}
fn classify(c: u8) -> Class {
    if (c >= u8(48) && c <= u8(57)) { return Class::Digit(usize(c - u8(48))); } else { unit };
    if (c >= u8(97) && c <= u8(122)) { return Class::Letter; } else { unit };
    if (c == u8(32)) { Class::Space } else { Class::Other(c) }
}
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), sum = usize(0)) {
        if (i >= len(s) || sum > usize(100000)) { break sum; } else { unit };
        continue(i + usize(1), sum + usize(read(element(s, i))));
    }
}
fn note(r: ref<write,Record>) -> unit {
    let e = read(r@errors);
    if (e < usize(1000)) { store(r@errors, e + usize(1)); } else { unit };
}
fn long(e: Event, s: span<read,u8>, w: span<write,u8>, t: span<write,usize>, r: ref<write,Record>, n: usize) -> usize {
    let used10 = read(r@used);
    if (used10 >= len(w)) {
        note(r);
        return usize(126);
    } else { unit };
    store(element(w, used10), u8(74));
    store(r@used, used10 + usize(1));
    if (len(s) <= usize(2)) {
        note(r);
        return usize(68);
    } else { unit };
    let head12 = read(element(s, usize(2)));
    if (head12 > u8(106)) { store(r@last, head12); } else { store(r@width, usize(head12)); };
    let used18 = read(r@used);
    if (used18 >= len(w)) {
        note(r);
        return usize(177);
    } else { unit };
    store(element(w, used18), u8(41));
    store(r@used, used18 + usize(1));
    if (len(s) <= usize(4)) {
        note(r);
        return usize(60);
    } else { unit };
    let head22 = read(element(s, usize(4)));
    if (head22 > u8(122)) { store(r@last, head22); } else { store(r@width, usize(head22)); };
    let used27 = read(r@used);
    if (used27 >= len(w)) {
        note(r);
        return usize(153);
    } else { unit };
    store(element(w, used27), u8(248));
    store(r@used, used27 + usize(1));
    let used32 = read(r@used);
    if (used32 >= len(w)) {
        note(r);
        return usize(101);
    } else { unit };
    store(element(w, used32), u8(16));
    store(r@used, used32 + usize(1));
    if (len(s) <= usize(3)) {
        note(r);
        return usize(43);
    } else { unit };
    let head38 = read(element(s, usize(3)));
    if (head38 > u8(33)) { store(r@last, head38); } else { store(r@width, usize(head38)); };
    let count43 = loop (i = usize(0), c = usize(0)) {
        if (i >= len(s)) { break c; } else { unit };
        let here = read(element(s, i));
        if (here == u8(59)) { continue(i + usize(1), c + usize(1)); } else { unit };
        if (here == u8(60)) { break c; } else { unit };
        continue(i + usize(1), c);
    };
    if (count43 > usize(3)) { note(r); } else { unit };
    n
}
