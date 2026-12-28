sum Verdict { Balanced, Mismatch(usize), Unclosed(usize), NoMemory, }

fn closer_of(c: u8) -> u8 {
    if (c == u8(40)) { u8(41) } else {
        if (c == u8(91)) { u8(93) } else {
            if (c == u8(123)) { u8(125) } else { u8(0) }
        }
    }
}

fn is_closer(c: u8) -> bool {
    c == u8(41) || c == u8(93) || c == u8(125)
}

fn scan(text: span<read,u8>, stack: span<write,u8>) -> Verdict {
    loop (i = usize(0), depth = usize(0)) {
        if (i < len(text)) {
            let c = read(element(text, i));
            let wanted = closer_of(c);
            if (wanted != u8(0)) {
                assert(depth < len(stack));
                store(element(stack, depth), wanted);
                continue(i + usize(1), depth + usize(1));
            } else {
                if (is_closer(c)) {
                    if (depth == usize(0)) { break Verdict::Mismatch(i); } else { };
                    let top = depth - usize(1);
                    assert(top < len(stack));
                    if (read(element(stack, top)) == c) {
                        continue(i + usize(1), top);
                    } else { break Verdict::Mismatch(i); }
                } else { continue(i + usize(1), depth); }
            }
        } else {
            break if (depth == usize(0)) { Verdict::Balanced } else { Verdict::Unclosed(depth) };
        }
    }
}

fn check(text: span<read,u8>) -> Verdict {
    match try_heap_array<u8>(len(text)) {
        None => { Verdict::NoMemory },
        Some(stack) => {
            let verdict = loan_write(stack) { |w| scan(text, array_span(w)) };
            release_heap(stack);
            release_heap(stack);
            verdict
        },
    }
}

fn code(v: Verdict) -> usize {
    match v {
        Balanced => { usize(0) },
        Mismatch(at) => { if (at < usize(100)) { usize(100) + at } else { usize(999) } },
        Unclosed(depth) => { if (depth < usize(100)) { usize(200) + depth } else { usize(999) } },
        NoMemory => { usize(999) },
    }
}

fn main() -> unit {
    let good = Array<u8,17>{
        u8(102), u8(40), u8(97), u8(91), u8(49), u8(93), u8(44), u8(32), u8(123), u8(98), u8(58), u8(32), u8(40), u8(99), u8(41), u8(125),
        u8(41)
    };
    let a = loan_read(good) { |r| code(check(array_span(r))) };
    assert(a == usize(0));
    let crossed = Array<u8,6>{u8(40), u8(97), u8(91), u8(98), u8(41), u8(93)};
    let b = loan_read(crossed) { |r| code(check(array_span(r))) };
    assert(b == usize(104));
    let open = Array<u8,3>{u8(123), u8(123), u8(40)};
    let c = loan_read(open) { |r| code(check(array_span(r))) };
    assert(c == usize(203));
    let nothing = Array<u8,0>{};
    let d = loan_read(nothing) { |r| code(check(array_span(r))) };
    assert(d == usize(0));
}
