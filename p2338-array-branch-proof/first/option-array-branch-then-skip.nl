fn change(input: Array<Option<u8>,3>, i: usize, requested: usize, incoming: Option<u8>) -> Array<Option<u8>,3> {
    let copied = input;
    loan_write(copied) { |root|
        let whole = array_span(root);
        if (i == requested && i < usize(1)) {
            let index = i + usize(1);
            replace(element(whole, index), incoming);
            unit
        } else { unit };
        unit
    };
    copied
}

fn pick(input: Array<Option<u8>,3>, index: usize) -> u8 {
    loan_read(input) { |root|
        let whole = array_span(root);
        if (index < len(whole)) {
            let picked = read(element(whole, index));
            match picked { None => { u8(0) }, Some(value) => { value } }
        } else { u8(0) }
    }
}

fn main() -> unit {
    let original = Array<Option<u8>,3>{
        Option<u8>::Some(u8(29)), Option<u8>::Some(u8(57)), Option<u8>::Some(u8(83))
    };
    let first = Option<u8>::Some(u8(71));
    let skipped = Option<u8>::Some(u8(103));
    let last = Option<u8>::Some(u8(97));
    let written = change(original, usize(0), usize(0), first);
    let untouched = change(written, usize(1), usize(1), skipped);
    let next = change(untouched, usize(0), usize(0), last);
    let initial = pick(original, usize(1));
    let after_write = pick(written, usize(1));
    let after_skip = pick(untouched, usize(1));
    let after_next = pick(next, usize(1));
    let sibling0 = pick(next, usize(0));
    let sibling2 = pick(next, usize(2));
    assert(initial == u8(57));
    assert(after_write == u8(71));
    assert(after_skip == u8(71));
    assert(after_next == u8(97));
    assert(sibling0 == u8(29));
    assert(sibling2 == u8(83));
    unit
}
