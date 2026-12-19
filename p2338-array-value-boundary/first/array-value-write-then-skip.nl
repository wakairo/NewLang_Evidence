fn change(input: Array<usize,3>, requested: usize, incoming: usize) -> Array<usize,3> {
    let copied = input;
    loan_write(copied) { |root|
        let view = array_span(root);
        let observation = read(element(view, usize(0)));
        let index = observation + usize(0);
        if (observation == requested && observation < usize(1) && index < len(view)) {
            replace(element(view, index), incoming);
            unit
        } else { unit };
        unit
    };
    copied
}

fn pick(input: Array<usize,3>, index: usize) -> usize {
    loan_read(input) { |root|
        let view = array_span(root);
        if (index < len(view)) { read(element(view, index)) } else { usize(0) }
    }
}

fn main() -> unit {
    let original = Array<usize,3>{usize(0), usize(57), usize(83)};
    let written = change(original, usize(0), usize(2));
    let untouched = change(written, usize(2), usize(103));
    let initial = pick(original, usize(0));
    let after_write = pick(written, usize(0));
    let after_skip = pick(untouched, usize(0));
    let first_sibling = pick(untouched, usize(1));
    let second_sibling = pick(untouched, usize(2));
    assert(initial == usize(0));
    assert(after_write == usize(2));
    assert(after_skip == usize(2));
    assert(first_sibling == usize(57));
    assert(second_sibling == usize(83));
    unit
}
