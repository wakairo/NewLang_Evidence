"""Build Track F fixtures with an independent oracle."""
import json
from pathlib import Path

out = Path("cases")
out.mkdir()
cases = {}
def save(label, code, expected, trace=None):
    (out / (label + ".nl")).write_text(code)
    item = {"language": "accept" if trace is not None else "reject", "expected": expected}
    if trace is not None:
        item["trace"] = trace
    cases[label] = item

root = """struct Mark { key: u8 }
struct Ticket { turn: usize, home: LifetimeDomain, address: ptr<Mark>, backing: Allocation }
fn walk(left: bool, stop: bool) -> usize {
    match try_allocate_one<Mark>() {
        None => { usize(201) },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let vacant = into_slot<Mark>(raw);
            let governing = lifetime_domain();
            let ptr0 = loan_read(governing) { |e| initialize(vacant, Mark { key: u8(61) }, e) };
            let packed = Ticket { turn: usize(3), home: governing, address: ptr0, backing: allocation };
            let answer = loop (i = usize(0), carry = packed, code = usize(0)) {
                let Ticket { turn, home, address, backing } = carry;
                if (i < usize(2)) {
                    let still = loan_read(home) { |d|
                        let field = ref_from_ptr(read, address, d);
                        read(field@key)
                    };
                    assert(still == u8(61));
                    if (left) {
                        continue(i + usize(1), Ticket { turn: usize(21), home: home, address: address, backing: backing }, usize(81));
                    } else {
                        continue(i + usize(1), Ticket { turn: usize(32), home: home, address: address, backing: backing }, usize(92));
                    }
                } else {
                    if (left) {
                        assert(turn == usize(21) && code == usize(81))
                    } else {
                        assert(turn == usize(32) && code == usize(92))
                    };
                    if (stop) {
                        let hole = loan_exclusive_read(home) { |d| destroy(address, d) };
                        let dead = erase_slot<Mark>(hole);
                        finalize_domain(home);
                        deallocate(backing, dead);
                        return usize(153);
                    } else {
                        break Ticket { turn: code, home: home, address: address, backing: backing };
                    }
                }
            };
            let Ticket { turn: result, home: last, address: place, backing: token } = answer;
            let key = loan_read(last) { |d| let a = ref_from_ptr(read, place, d); read(a@key) };
            assert(key == u8(61));
            let hole = loan_exclusive_read(last) { |d| destroy(place, d) };
            let dead = erase_slot<Mark>(hole);
            finalize_domain(last);
            deallocate(token, dead);
            result
        },
    }
}
fn main() -> unit {
    let a = walk(true, true);
    let b = walk(false, false);
    let c = walk(true, false);
    assert(a == usize(153) || a == usize(201));
    assert(b == usize(92) || b == usize(201));
    assert(c == usize(81) || c == usize(201))
}
"""
trace_three = {"0":"A1 F1 A2 F2 A3 F3", "1":"N1 A2 F2 A3 F3",
               "2":"A1 F1 N2 A3 F3", "3":"A1 F1 A2 F2 N3"}
save("root-middle-two-copy-two-exits", root,
     "same actual root/Allocation/Domain; two backedge families; Copy values are 81/92, Return 153 and failed allocation 201",
     trace_three)
save("root-return-leaves-responsibility", root.replace(
    "                        finalize_domain(home);\n                        deallocate(backing, dead);",
    "                        finalize_domain(home);"),
     "Return with the matching Allocation and Storage still live must fail scope exit")
save("root-loop-falls-through", root.replace(
    "                        break Ticket { turn: code, home: home, address: address, backing: backing };",
    "                        let Ticket { turn: marker, home: last, address: remembered, backing: acquired } = Ticket { turn: code, home: home, address: address, backing: backing };\n                        let slot = loan_exclusive_read(last) { |d| destroy(remembered, d) };\n                        let vacant = erase_slot<Mark>(slot);\n                        finalize_domain(last);\n                        deallocate(acquired, vacant)"),
     "a normal fall-through cannot implicitly recur")

raw = """struct Record { data: u64 }
struct Carry { tag: u8, life: LifetimeDomain }
fn run(mode: u8) -> usize {
    match try_allocate_one<Record>() {
        None => { usize(200) },
        Some(gift) => {
            let OneBacking { allocation, raw } = gift;
            loan_read(raw) { |w| storage_write_byte(w, usize(0), byte(u8(17))); unit };
            let initial = Carry { tag: u8(0), life: lifetime_domain() };
            let result = loop (i = usize(0), count = usize(4), holder = initial) {
                let Carry { tag, life } = holder;
                if (i < usize(2)) {
                    if (mode == u8(1)) {
                        continue(i + usize(1), usize(27), Carry { tag: u8(65), life: life });
                    } else {
                        continue(i + usize(1), usize(38), Carry { tag: u8(76), life: life });
                    }
                } else {
                    if (mode == u8(2)) {
                        assert(tag == u8(76) && count == usize(38));
                        finalize_domain(life);
                        deallocate(allocation, raw);
                        return usize(88);
                    } else {
                        if (mode == u8(1)) {
                            assert(tag == u8(65) && count == usize(27));
                            loan_read(raw) { |a|
                                storage_write_byte(a, usize(1), byte(u8(99)));
                                storage_write_byte(a, usize(2), byte(u8(52)));
                                unit
                            };
                            break Carry { tag: tag, life: life };
                        } else {
                            assert(tag == u8(76) && count == usize(38));
                            loan_read(raw) { |b|
                                storage_write_byte(b, usize(1), byte(u8(99)));
                                storage_write_byte(b, usize(2), byte(u8(143)));
                                unit
                            };
                            break Carry { tag: tag, life: life };
                        }
                    }
                }
            };
            let x = loan_read(raw) { |r| u8(storage_read_byte(r, usize(0))) };
            let y = loan_read(raw) { |r| u8(storage_read_byte(r, usize(1))) };
            let z = loan_read(raw) { |r| u8(storage_read_byte(r, usize(2))) };
            assert(x == u8(17) && y == u8(99));
            let Carry { tag: t, life: end } = result;
            if (mode == u8(1)) { assert(z == u8(52) && t == u8(65)) }
            else { assert(z == u8(143) && t == u8(76)) };
            finalize_domain(end);
            deallocate(allocation, raw);
            usize(35)
        },
    }
}
fn main() -> unit {
    let a = run(u8(0)); let b = run(u8(1)); let c = run(u8(2));
    assert(a == usize(35) || a == usize(200));
    assert(b == usize(35) || b == usize(200));
    assert(c == usize(88) || c == usize(200))
}
"""
save("raw-two-breaks-return", raw, "two normal breaks write all observed offsets with common 99 and alternatives 52/143; Return 88 is excluded",
     trace_three)
save("raw-one-break-uninitialized", raw.replace(
    "                                storage_write_byte(b, usize(2), byte(u8(143)));\n",
    ""), "one reachable Break does not initialize offset 2; reject at post-loop load")
save("return-only-after-recurrence", """struct Carry { phase: u8, domain: LifetimeDomain }
fn calc() -> usize {
    let start = Carry { phase: u8(7), domain: lifetime_domain() };
    loop (slot = start, n = usize(0)) {
        let Carry { phase, domain } = slot;
        if (n < usize(2)) {
            continue(Carry { phase: u8(112), domain: domain }, n + usize(1));
        } else {
            assert(phase == u8(112));
            finalize_domain(domain);
            return usize(132);
        }
    }
}
fn main() -> unit { let returned = calc(); assert(returned == usize(132)); }
""", "the normal loop result does not exist; last Return closes the carried obligation", {"0": ""})
save("second-iteration-copy-bound", """struct Carry { phase: usize, domain: LifetimeDomain }
fn main() -> unit {
    let start = Carry { phase: usize(7), domain: lifetime_domain() };
    let result = loop (i = usize(0), slot = start, count = usize(22)) {
        let Carry { phase, domain } = slot;
        if (i == usize(0)) {
            continue(usize(1), Carry { phase: usize(38), domain: domain }, usize(18446744073709551615));
        } else {
            break Carry { phase: count + usize(1), domain: domain };
        }
    };
    let Carry { phase: answer, domain: last } = result;
    assert(answer == usize(39));
    finalize_domain(last)
}
""", "second-round addition of the independent Copy slot lacks its arithmetic precondition")
save("other-domain-on-later-edge", """struct Carry { phase: usize, domain: LifetimeDomain }
fn main() -> unit {
    let start = Carry { phase: usize(7), domain: lifetime_domain() };
    let result = loop (i = usize(0), slot = start, count = usize(22)) {
        let Carry { phase, domain } = slot;
        if (i == usize(0)) {
            continue(usize(1), Carry { phase: usize(38), domain: domain }, usize(37));
        } else {
            if (i == usize(1)) {
                finalize_domain(domain);
                continue(usize(2), Carry { phase: usize(39), domain: lifetime_domain() }, usize(38));
            } else {
                break Carry { phase: count, domain: domain };
            }
        }
    };
    let Carry { phase: answer, domain: last } = result;
    assert(answer == usize(38));
    finalize_domain(last)
}
""", "the second reachable Continue transfers a different actual Domain; same-origin rule cannot be used")
save("captured-availability-on-later-edge", """struct Carry { phase: u8, domain: LifetimeDomain }
fn main() -> unit {
    let outside = lifetime_domain();
    let init = Carry { phase: u8(0), domain: lifetime_domain() };
    let result = loop (slot = init, i = usize(0)) {
        let Carry { phase, domain } = slot;
        if (i == usize(0)) {
            continue(Carry { phase: u8(1), domain: domain }, usize(1));
        } else {
            if (i == usize(1)) {
                finalize_domain(outside);
                continue(Carry { phase: u8(2), domain: domain }, usize(2));
            } else {
                break Carry { phase: phase, domain: domain };
            }
        }
    };
    let Carry { phase, domain } = result;
    finalize_domain(domain);
    finalize_domain(outside)
}
""", "the second reachable Continue cannot change captured affine availability")
(out / "oracle.json").write_text(json.dumps(cases, indent=2) + "\n")
