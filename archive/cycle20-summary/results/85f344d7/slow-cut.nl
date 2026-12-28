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
    if (len(s) >= usize(5)) {
        let part = subspan(s, usize(1), usize(4));
        let sum = total(part);
        if (sum == usize(76)) { return usize(201); } else { unit };
        if (n < len(part)) { store(r@last, read(element(part, n))); } else { unit };
    } else {
        store(r@width, usize(5));
    };
    let used10 = read(r@used);
    if (used10 >= len(w)) {
        note(r);
        return usize(126);
    } else { unit };
    store(r@used, used10 + usize(1));
    if (len(s) <= usize(2)) {
        note(r);
        return usize(68);
    } else { unit };
    if (len(s) >= usize(4)) {
        let part = subspan(s, usize(1), usize(3));
        let sum = total(part);
        if (sum == usize(176)) { return usize(267); } else { unit };
        if (n < len(part)) { store(r@last, read(element(part, n))); } else { unit };
    } else {
        store(r@width, usize(4));
    };
    let used18 = read(r@used);
    if (used18 >= len(w)) {
        note(r);
        return usize(177);
    } else { unit };
    store(r@used, used18 + usize(1));
    let pairs20 = loop (i = usize(0), found = usize(0)) {
        if (i >= len(s) || found > usize(75)) { break found; } else { unit };
        let more = loop (j = i + usize(1), c = usize(0)) {
            if (j >= len(s) || c > usize(6)) { break c; } else { unit };
            if (read(element(s, i)) == read(element(s, j))) { continue(j + usize(1), c + usize(1)); } else { unit };
            continue(j + usize(1), c);
        };
        if (more > usize(0) && i < len(w)) { store(element(w, i), u8(168)); } else { unit };
        continue(i + usize(1), found + usize(1));
    };
    match find(s, usize(2), u8(13)) {
        None => { store(r@errors, usize(3)); },
        Some(at) => {
            if (at < len(s) && at < len(w)) {
                store(element(w, at), read(element(s, at)));
            } else {
                note(r);
            };
        },
    };
    if (len(s) <= usize(4)) {
        note(r);
        return usize(60);
    } else { unit };
    let head22 = read(element(s, usize(4)));
    if (len(s) >= usize(6)) {
        let part = subspan(s, usize(2), usize(4));
        let sum = total(part);
        if (sum == usize(206)) { return usize(219); } else { unit };
        if (n < len(part)) { store(r@last, read(element(part, n))); } else { unit };
    } else {
        store(r@width, usize(6));
    };
    let sum25 = total(s);
    let parts25 = read(r@width);
    let mean25 = if (parts25 != usize(0)) { sum25 / parts25 } else { usize(2) };
    let pairs26 = loop (i = usize(0), found = usize(0)) {
        if (i >= len(s) || found > usize(88)) { break found; } else { unit };
        let more = loop (j = i + usize(1), c = usize(0)) {
            if (j >= len(s) || c > usize(7)) { break c; } else { unit };
            if (read(element(s, i)) == read(element(s, j))) { continue(j + usize(1), c + usize(1)); } else { unit };
            continue(j + usize(1), c);
        };
        if (more > usize(0) && i < len(w)) { store(element(w, i), u8(253)); } else { unit };
        continue(i + usize(1), found + usize(1));
    };
    if (pairs26 == usize(6)) { store(r@last, u8(7)); } else { unit };
    let used27 = read(r@used);
    if (used27 >= len(w)) {
        note(r);
        return usize(153);
    } else { unit };
    store(element(w, used27), u8(248));
    store(r@used, used27 + usize(1));
    let want28 = read(r@width);
    if (want28 > len(w)) { return usize(355); } else { unit };
    let room28 = len(w) - want28;
    if (room28 >= usize(3)) {
        let place28 = want28 + usize(2);
        store(element(w, place28), u8(210));
    } else {
        note(r);
        if (n == usize(3)) { return room28; } else { unit };
    };
    loop (i = usize(1)) {
        if (i >= len(t)) { break unit; } else { unit };
        let before = read(element(t, i - usize(1)));
        let now = read(element(t, i));
        if (before > now) {
            store(element(t, i - usize(1)), now);
            store(element(t, i), before);
        } else { unit };
        continue(i + usize(1));
    };
    let count30 = loop (i = usize(0), c = usize(0)) {
        if (i >= len(s)) { break c; } else { unit };
        let here = read(element(s, i));
        if (here == u8(22)) { continue(i + usize(1), c + usize(1)); } else { unit };
        if (here == u8(23)) { break c; } else { unit };
        continue(i + usize(1), c);
    };
    if (count30 > usize(22)) { note(r); } else { unit };
    if (n < len(s)) {
        match classify(read(element(s, n))) {
            Digit(d) => {
                if (d < len(t)) { store(element(t, d), n); } else { unit };
            },
            Letter => { store(r@width, usize(30)); },
            Space => { unit },
            Other(c) => {
                if (c > u8(218)) { note(r); } else { store(r@last, c); };
            },
        };
    } else { unit };
    let used32 = read(r@used);
    if (used32 >= len(w)) {
        note(r);
        return usize(101);
    } else { unit };
    if (len(s) <= usize(3)) {
        note(r);
        return usize(43);
    } else { unit };
    let head38 = read(element(s, usize(3)));
    if (head38 > u8(33)) { store(r@last, head38); } else { store(r@width, usize(head38)); };
    match find(s, usize(3), u8(26)) {
        None => { store(r@errors, usize(5)); },
        Some(at) => {
            if (at < len(s) && at < len(w)) {
                store(element(w, at), read(element(s, at)));
            } else {
                note(r);
            };
        },
    };
    let want40 = read(r@width);
    if (want40 > len(w)) { return usize(340); } else { unit };
    let room40 = len(w) - want40;
    if (room40 >= usize(6)) {
        let place40 = want40 + usize(5);
        store(element(w, place40), u8(92));
    } else {
        note(r);
        if (n == usize(3)) { return room40; } else { unit };
    };
    if (len(s) >= usize(1)) {
        let part = subspan(s, usize(0), usize(1));
        let sum = total(part);
        if (sum == usize(116)) { return usize(233); } else { unit };
        if (n < len(part)) { store(r@last, read(element(part, n))); } else { unit };
    } else {
        store(r@width, usize(1));
    };
    let sum42 = total(s);
    let parts42 = read(r@width);
    let mean42 = if (parts42 != usize(0)) { sum42 / parts42 } else { usize(3) };
    if (mean42 < len(t)) {
        store(element(t, mean42), sum42);
    } else {
        if (sum42 > usize(605)) { note(r); } else { unit };
    };
    let count43 = loop (i = usize(0), c = usize(0)) {
        if (i >= len(s)) { break c; } else { unit };
        let here = read(element(s, i));
        if (here == u8(59)) { continue(i + usize(1), c + usize(1)); } else { unit };
        if (here == u8(60)) { break c; } else { unit };
        continue(i + usize(1), c);
    };
    n
}
