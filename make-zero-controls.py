from pathlib import Path
import json

out = Path('zero-controls')
out.mkdir()
cases = {}
def add(name, code, language, expected):
    (out/(name + '.nl')).write_text(code)
    cases[name] = dict(language=language, expected=expected)

add('return-only-single-rebuilt-owner', """struct Owned { n: usize, life: LifetimeDomain }
fn run() -> usize {
    let orig = Owned { n: usize(0), life: lifetime_domain() };
    loop (s = orig) {
        let Owned { n, life } = s;
        if (n < usize(2)) {
            continue(Owned { n: n + usize(1), life: life });
        } else {
            finalize_domain(life);
            return usize(132);
        }
    }
}
fn main() -> unit { let result = run(); assert(result == usize(132)); }
""", 'accept', 'correct one-slot same-owner reconstruction, followed by only Return')
add('zero-normal-unchanged-owner', """struct Carry { phase: u8, domain: LifetimeDomain }
fn main() -> unit {
    let start = Carry { phase: u8(7), domain: lifetime_domain() };
    loop (n = usize(1), slot = start) {
        let current = slot@phase;
        assert(current == u8(7));
        continue(n, slot);
    }
}
""", 'compile-only', 'no Break or Return, existing whole affine carry form, with a closed invariant')
add('zero-normal-only-copy', """fn main() -> unit {
    loop (n = usize(1), phase = u8(7)) {
        continue(n, phase);
    }
}
""", 'compile-only', 'no Break or Return, only Copy, intentionally nonterminating')
add('other-backing-at-entry', """struct Mark { key: u8 }
struct Ticket { address: ptr<Mark>, token: Allocation, home: LifetimeDomain, n: usize }
fn main() -> unit {
    match try_allocate_one<Mark>() {
        None => { unit },
        Some(first) => {
            let OneBacking { allocation: original, raw: original_raw } = first;
            match try_allocate_one<Mark>() {
                None => { deallocate(original, original_raw) },
                Some(second) => {
                    let OneBacking { allocation: other, raw: other_raw } = second;
                    let place = into_slot<Mark>(original_raw);
                    let source = lifetime_domain();
                    let address = loan_read(source) { |d| initialize(place, Mark { key: u8(61) }, d) };
                    let packed = Ticket { address: address, token: other, home: source, n: usize(0) };
                    let result = loop (i = usize(0), ticket = packed) {
                        let Ticket { address, token, home, n } = ticket;
                        if (i < usize(2)) {
                            continue(i + usize(1), Ticket { address: address, token: token, home: home, n: i + usize(1) });
                        } else {
                            break Ticket { address: address, token: token, home: home, n: n };
                        }
                    };
                    let Ticket { address, token, home, n } = result;
                    let empty = loan_exclusive_read(home) { |d| destroy(address, d) };
                    finalize_domain(home);
                    deallocate(original, erase_slot<Mark>(empty));
                    deallocate(token, other_raw)
                },
            }
        },
    }
}
""", 'reject', 'wrapper Allocation names the second region even though the pointer and Domain govern the first; reject under the paired-root analysis')
(out/'oracle.json').write_text(json.dumps(cases,indent=2)+'\n')
