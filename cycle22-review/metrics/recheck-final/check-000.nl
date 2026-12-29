sum Event { K0(usize), K1(usize), K2(usize), K3(usize), K4(usize), K5(usize), K6(usize), K7(usize), K8(usize), K9(usize), K10(usize), K11(usize), K12(usize), K13(usize), }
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
    if (len(s) >= usize(4)) {
        let part = subspan(s, usize(3), usize(1));
        let sum = total(part);
        if (sum == usize(117)) { return usize(221); } else { unit };
        if (n < len(part)) { store(r@last, read(element(part, n))); } else { unit };
    } else {
        store(r@width, usize(4));
    };
    let count2 = loop (i = usize(0), c = usize(0)) {
        if (i >= len(s)) { break c; } else { unit };
        let here = read(element(s, i));
        if (here == u8(2)) { continue(i + usize(1), c + usize(1)); } else { unit };
        if (here == u8(3)) { break c; } else { unit };
        continue(i + usize(1), c);
    };
    if (count2 > usize(24)) { note(r); } else { unit };
    let sum3 = total(s);
    let parts3 = read(r@width);
    let mean3 = if (parts3 != usize(0)) { sum3 / parts3 } else { usize(1) };
    if (mean3 < len(t)) {
        store(element(t, mean3), sum3);
    } else {
        if (sum3 > usize(252)) { note(r); } else { unit };
    };
    if (n < len(s)) {
        match classify(read(element(s, n))) {
            Digit(d) => {
                if (d < len(t)) { store(element(t, d), n); } else { unit };
            },
            Letter => { store(r@width, usize(27)); },
            Space => { unit },
            Other(c) => {
                if (c > u8(163)) { note(r); } else { store(r@last, c); };
            },
        };
    } else { unit };
    let used5 = read(r@used);
    if (used5 >= len(w)) {
        note(r);
        return usize(102);
    } else { unit };
    store(element(w, used5), u8(212));
    store(r@used, used5 + usize(1));
    let pairs6 = loop (i = usize(0), found = usize(0)) {
        if (i >= len(s) || found > usize(36)) { break found; } else { unit };
        let more = loop (j = i + usize(1), c = usize(0)) {
            if (j >= len(s) || c > usize(3)) { break c; } else { unit };
            if (read(element(s, i)) == read(element(s, j))) { continue(j + usize(1), c + usize(1)); } else { unit };
            continue(j + usize(1), c);
        };
        if (more > usize(0) && i < len(w)) { store(element(w, i), u8(134)); } else { unit };
        continue(i + usize(1), found + usize(1));
    };
    if (pairs6 == usize(2)) { store(r@last, u8(9)); } else { unit };
    let want7 = read(r@width);
    if (want7 > len(w)) { return usize(378); } else { unit };
    let room7 = len(w) - want7;
    if (room7 >= usize(3)) {
        let place7 = want7 + usize(2);
        store(element(w, place7), u8(53));
    } else {
        note(r);
        if (n == usize(4)) { return room7; } else { unit };
    };
    match find(s, usize(3), u8(22)) {
        None => { store(r@errors, usize(2)); },
        Some(at) => {
            if (at < len(s) && at < len(w)) {
                store(element(w, at), read(element(s, at)));
            } else {
                note(r);
            };
        },
    };
    loop (i = usize(2)) {
        if (i >= len(t)) { break unit; } else { unit };
        let before = read(element(t, i - usize(2)));
        let now = read(element(t, i));
        if (before > now) {
            store(element(t, i - usize(2)), now);
            store(element(t, i), before);
        } else { unit };
        continue(i + usize(1));
    };
    if (len(s) <= usize(1)) {
        note(r);
        return usize(14);
    } else { unit };
    let head10 = read(element(s, usize(1)));
    if (head10 > u8(69)) { store(r@last, head10); } else { store(r@width, usize(head10)); };
    let want11 = read(r@width);
    if (want11 > len(w)) { return usize(347); } else { unit };
    let room11 = len(w) - want11;
    if (room11 >= usize(3)) {
        let place11 = want11 + usize(2);
        store(element(w, place11), u8(46));
    } else {
        note(r);
        if (n == usize(6)) { return room11; } else { unit };
    };
    loop (i = usize(3)) {
        if (i >= len(t)) { break unit; } else { unit };
        let before = read(element(t, i - usize(3)));
        let now = read(element(t, i));
        if (before > now) {
            store(element(t, i - usize(3)), now);
            store(element(t, i), before);
        } else { unit };
        continue(i + usize(1));
    };
    let count13 = loop (i = usize(0), c = usize(0)) {
        if (i >= len(s)) { break c; } else { unit };
        let here = read(element(s, i));
        if (here == u8(4)) { continue(i + usize(1), c + usize(1)); } else { unit };
        if (here == u8(5)) { break c; } else { unit };
        continue(i + usize(1), c);
    };
    if (count13 > usize(34)) { note(r); } else { unit };
    if (len(s) <= usize(4)) {
        note(r);
        return usize(90);
    } else { unit };
    let head14 = read(element(s, usize(4)));
    if (head14 > u8(65)) { store(r@last, head14); } else { store(r@width, usize(head14)); };
    match find(s, usize(2), u8(56)) {
        None => { store(r@errors, usize(6)); },
        Some(at) => {
            if (at < len(s) && at < len(w)) {
                store(element(w, at), read(element(s, at)));
            } else {
                note(r);
            };
        },
    };
    if (len(s) >= usize(2)) {
        let part = subspan(s, usize(0), usize(2));
        let sum = total(part);
        if (sum == usize(140)) { return usize(243); } else { unit };
        if (n < len(part)) { store(r@last, read(element(part, n))); } else { unit };
    } else {
        store(r@width, usize(2));
    };
    let used17 = read(r@used);
    if (used17 >= len(w)) {
        note(r);
        return usize(186);
    } else { unit };
    store(element(w, used17), u8(183));
    store(r@used, used17 + usize(1));
    let sum18 = total(s);
    let parts18 = read(r@width);
    let mean18 = if (parts18 != usize(0)) { sum18 / parts18 } else { usize(2) };
    if (mean18 < len(t)) {
        store(element(t, mean18), sum18);
    } else {
        if (sum18 > usize(856)) { note(r); } else { unit };
    };
    let pairs19 = loop (i = usize(0), found = usize(0)) {
        if (i >= len(s) || found > usize(67)) { break found; } else { unit };
        let more = loop (j = i + usize(1), c = usize(0)) {
            if (j >= len(s) || c > usize(6)) { break c; } else { unit };
            if (read(element(s, i)) == read(element(s, j))) { continue(j + usize(1), c + usize(1)); } else { unit };
            continue(j + usize(1), c);
        };
        if (more > usize(0) && i < len(w)) { store(element(w, i), u8(131)); } else { unit };
        continue(i + usize(1), found + usize(1));
    };
    if (pairs19 == usize(8)) { store(r@last, u8(5)); } else { unit };
    if (n < len(s)) {
        match classify(read(element(s, n))) {
            Digit(d) => {
                if (d < len(t)) { store(element(t, d), n); } else { unit };
            },
            Letter => { store(r@width, usize(8)); },
            Space => { unit },
            Other(c) => {
                if (c > u8(230)) { note(r); } else { store(r@last, c); };
            },
        };
    } else { unit };
    let sum21 = total(s);
    let parts21 = read(r@width);
    let mean21 = if (parts21 != usize(0)) { sum21 / parts21 } else { usize(3) };
    if (mean21 < len(t)) {
        store(element(t, mean21), sum21);
    } else {
        if (sum21 > usize(406)) { note(r); } else { unit };
    };
    let used22 = read(r@used);
    if (used22 >= len(w)) {
        note(r);
        return usize(125);
    } else { unit };
    store(element(w, used22), u8(59));
    store(r@used, used22 + usize(1));
    if (len(s) >= usize(5)) {
        let part = subspan(s, usize(3), usize(2));
        let sum = total(part);
        if (sum == usize(29)) { return usize(207); } else { unit };
        if (n < len(part)) { store(r@last, read(element(part, n))); } else { unit };
    } else {
        store(r@width, usize(5));
    };
    loop (i = usize(2)) {
        if (i >= len(t)) { break unit; } else { unit };
        let before = read(element(t, i - usize(2)));
        let now = read(element(t, i));
        if (before > now) {
            store(element(t, i - usize(2)), now);
            store(element(t, i), before);
        } else { unit };
        continue(i + usize(1));
    };
    if (len(s) <= usize(3)) {
        note(r);
        return usize(9);
    } else { unit };
    let head25 = read(element(s, usize(3)));
    if (head25 > u8(189)) { store(r@last, head25); } else { store(r@width, usize(head25)); };
    let pairs26 = loop (i = usize(0), found = usize(0)) {
        if (i >= len(s) || found > usize(90)) { break found; } else { unit };
        let more = loop (j = i + usize(1), c = usize(0)) {
            if (j >= len(s) || c > usize(7)) { break c; } else { unit };
            if (read(element(s, i)) == read(element(s, j))) { continue(j + usize(1), c + usize(1)); } else { unit };
            continue(j + usize(1), c);
        };
        if (more > usize(0) && i < len(w)) { store(element(w, i), u8(145)); } else { unit };
        continue(i + usize(1), found + usize(1));
    };
    if (pairs26 == usize(0)) { store(r@last, u8(6)); } else { unit };
    let ran = loop (pc = usize(0), sp = usize(0), left = usize(500)) {
        if (pc >= len(s) || left == usize(0)) { break sp; } else { unit };
        let op = read(element(s, pc));
        let next = pc + usize(1);
        if (op == u8(27)) {
            if (next >= len(s)) { break usize(30); } else { unit };
            let to = usize(read(element(s, next)));
            if (n == usize(0) && to <= len(s)) { continue(to, sp, left - usize(1)); } else { unit };
            continue(next + usize(1), sp, left - usize(1));
        } else { unit };
        if (op == u8(28)) {
            if (sp < usize(2) || sp > len(t)) { break usize(92); } else { unit };
            let under = read(element(t, sp - usize(1)));
            if (under == usize(0)) {
                note(r);
                break usize(6);
            } else { unit };
            let over = read(element(t, sp - usize(2)));
            store(element(t, sp - usize(2)), over / under);
            continue(next, sp - usize(1), left - usize(1));
        } else { unit };
        if (op == u8(29)) {
            let used = read(r@used);
            if (used < len(w)) {
                store(element(w, used), u8(123));
                store(r@used, used + usize(1));
            } else { note(r); };
            continue(next, sp, left - usize(1));
        } else { unit };
        if (op == u8(30)) {
            if (sp > usize(0) && sp <= len(t)) {
                let top = read(element(t, sp - usize(1)));
                if (top > usize(11)) { store(r@width, top); } else { store(element(t, sp - usize(1)), top + usize(9)); };
            } else { note(r); };
            continue(next, sp, left - usize(1));
        } else { unit };
        if (op == u8(31)) {
            if (sp >= len(t)) { break usize(72); } else { unit };
            store(element(t, sp), usize(319));
            continue(next, sp + usize(1), left - usize(1));
        } else { unit };
        if (op == u8(32)) {
            if (sp < usize(2) || sp > len(t)) { break usize(31); } else { unit };
            let a = read(element(t, sp - usize(1)));
            let b = read(element(t, sp - usize(2)));
            store(element(t, sp - usize(2)), a % usize(1000) * { b % usize(1000) });
            continue(next, sp - usize(1), left - usize(1));
        } else { unit };
        if (op == u8(33)) {
            if (sp == usize(0)) { break usize(22); } else { unit };
            continue(next, sp - usize(1), left - usize(1));
        } else { unit };
        if (op == u8(34)) {
            match find(s, next, u8(73)) {
                None => { note(r); },
                Some(at) => { if (at < len(w)) { store(element(w, at), op); } else { unit }; },
            };
            if (read(r@errors) > usize(16)) { break sp; } else { unit };
            continue(next, sp, left - usize(1));
        } else { unit };
        if (op == u8(35)) {
            match find(s, next, u8(37)) {
                None => { note(r); },
                Some(at) => { if (at < len(w)) { store(element(w, at), op); } else { unit }; },
            };
            if (read(r@errors) > usize(5)) { break sp; } else { unit };
            continue(next, sp, left - usize(1));
        } else { unit };
        if (op == u8(36)) {
            if (next >= len(s)) { break usize(69); } else { unit };
            let to = usize(read(element(s, next)));
            if (n == usize(5) && to <= len(s)) { continue(to, sp, left - usize(1)); } else { unit };
            continue(next + usize(1), sp, left - usize(1));
        } else { unit };
        if (op == u8(37)) {
            if (sp > usize(0) && sp <= len(t)) {
                let top = read(element(t, sp - usize(1)));
                if (top > usize(20)) { store(r@width, top); } else { store(element(t, sp - usize(1)), top + usize(7)); };
            } else { note(r); };
            continue(next, sp, left - usize(1));
        } else { unit };
        if (op == u8(38)) {
            let used = read(r@used);
            if (used < len(w)) {
                store(element(w, used), u8(87));
                store(r@used, used + usize(1));
            } else { note(r); };
            continue(next, sp, left - usize(1));
        } else { unit };
        if (op == u8(39)) {
            if (sp == usize(0)) { break usize(62); } else { unit };
            continue(next, sp - usize(1), left - usize(1));
        } else { unit };
        if (op == u8(40)) {
            if (sp >= len(t)) { break usize(86); } else { unit };
            store(element(t, sp), usize(195));
            continue(next, sp + usize(1), left - usize(1));
        } else { unit };
        if (op == u8(41)) {
            if (sp < usize(2) || sp > len(t)) { break usize(70); } else { unit };
            let under = read(element(t, sp - usize(1)));
            if (under == usize(0)) {
                note(r);
                break usize(97);
            } else { unit };
            let over = read(element(t, sp - usize(2)));
            store(element(t, sp - usize(2)), over / under);
            continue(next, sp - usize(1), left - usize(1));
        } else { unit };
        if (op == u8(42)) {
            if (sp < usize(2) || sp > len(t)) { break usize(49); } else { unit };
            let a = read(element(t, sp - usize(1)));
            let b = read(element(t, sp - usize(2)));
            store(element(t, sp - usize(2)), a / usize(2) + b / usize(2));
            continue(next, sp - usize(1), left - usize(1));
        } else { unit };
        if (op == u8(43)) {
            if (sp > usize(0) && sp <= len(t)) {
                let top = read(element(t, sp - usize(1)));
                if (top > usize(28)) { store(r@width, top); } else { store(element(t, sp - usize(1)), top + usize(6)); };
            } else { note(r); };
            continue(next, sp, left - usize(1));
        } else { unit };
        if (op == u8(44)) {
            if (sp == usize(0)) { break usize(98); } else { unit };
            continue(next, sp - usize(1), left - usize(1));
        } else { unit };
        if (op == u8(45)) {
            match find(s, next, u8(62)) {
                None => { note(r); },
                Some(at) => { if (at < len(w)) { store(element(w, at), op); } else { unit }; },
            };
            if (read(r@errors) > usize(25)) { break sp; } else { unit };
            continue(next, sp, left - usize(1));
        } else { unit };
        if (op == u8(46)) {
            if (next >= len(s)) { break usize(44); } else { unit };
            let to = usize(read(element(s, next)));
            if (n == usize(4) && to <= len(s)) { continue(to, sp, left - usize(1)); } else { unit };
            continue(next + usize(1), sp, left - usize(1));
        } else { unit };
        continue(next, sp, left - usize(1));
    };
    match e {
        K0(x) => {
            let v0 = {
                let have = read(r@width);
                if (have < x) {
                    note(r);
                    x - have
                } else {
                    store(r@width, have - x);
                    have
                }
            };
            let v1 = {
                if (x < len(t) && n < len(t)) {
                    let a = read(element(t, x));
                    store(element(t, x), read(element(t, n)));
                    store(element(t, n), a);
                    a
                } else { usize(45) }
            };
            v0 % usize(1000) + v1 % usize(1000)
        },
        K1(x) => {
            if (x < len(t) && n < len(t)) {
                let a = read(element(t, x));
                store(element(t, x), read(element(t, n)));
                store(element(t, n), a);
                a
            } else { usize(22) }
        },
        K2(x) => {
            if (x > len(s)) { return usize(65); } else { unit };
            let rest = subspan(s, x, len(s) - x);
            let sum = total(rest);
            if (sum > usize(471)) { note(r); } else { unit };
            sum
        },
        K3(x) => {
            loop (i = x) {
                if (i >= len(w)) { break i; } else { unit };
                store(element(w, i), u8(20));
                if (i > usize(127)) { break usize(0); } else { unit };
                continue(i + usize(1));
            }
        },
        K4(x) => {
            let e = read(r@errors);
            let q = if (e == usize(0)) { usize(9) } else { n / e };
            store(r@errors, usize(0));
            q
        },
        K5(x) => {
            if (x < len(s)) {
                let c = read(element(s, x));
                if (c == u8(4)) { note(r); } else { store(r@last, c); };
                usize(c)
            } else { usize(23) }
        },
        K6(x) => {
            if (x < len(t) && n < len(t)) {
                let a = read(element(t, x));
                store(element(t, x), read(element(t, n)));
                store(element(t, n), a);
                a
            } else { usize(37) }
        },
        K7(x) => {
            if (x > len(s)) { return usize(96); } else { unit };
            let rest = subspan(s, x, len(s) - x);
            let sum = total(rest);
            if (sum > usize(360)) { note(r); } else { unit };
            sum
        },
        K8(x) => {
            if (x < len(s)) {
                let c = read(element(s, x));
                if (c == u8(7)) { note(r); } else { store(r@last, c); };
                usize(c)
            } else { usize(93) }
        },
        K9(x) => {
            let e = read(r@errors);
            let q = if (e == usize(0)) { usize(9) } else { n / e };
            store(r@errors, usize(0));
            q
        },
        K10(x) => {
            loop (i = x) {
                if (i >= len(w)) { break i; } else { unit };
                store(element(w, i), u8(83));
                if (i > usize(29)) { break usize(0); } else { unit };
                continue(i + usize(1));
            }
        },
        K11(x) => {
            let have = read(r@width);
            if (have < x) {
                note(r);
                x - have
            } else {
                store(r@width, have - x);
                have
            }
        },
        K12(x) => {
            let e = read(r@errors);
            let q = if (e == usize(0)) { usize(8) } else { n / e };
            store(r@errors, usize(0));
            q
        },
        K13(x) => {
            let have = read(r@width);
            if (have < x) {
                note(r);
                x - have
            } else {
                store(r@width, have - x);
                have
            }
        },
    }
}
