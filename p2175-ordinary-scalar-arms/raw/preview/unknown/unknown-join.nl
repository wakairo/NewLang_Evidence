struct PortState { mode: u8, sibling: usize, tag: u8 }

fn choose_mode(destination: ref<write,u8>, branch: bool, input: usize) -> unit {
    if (branch) {
        replace(destination, u8(79));
        return unit;
    } else {
        input / usize(4);
        input < usize(23);
        replace(destination, u8(88));
        unit
    }
}

fn main() -> unit {
    let port = PortState { mode: u8(12), sibling: usize(95), tag: u8(7) };
    let small = usize(1);
    let large = usize(4);
    let take_then = small < large;
    let take_else = large < small;
    let amount = if (take_then) { usize(23) } else { usize(24) };
    loan_write(port@mode) { |writer|
        choose_mode(writer, take_then, amount)
    };
    let after_first = port@mode;
    let preserved_first = port@sibling;
    loan_write(port@mode) { |writer|
        choose_mode(writer, take_else, amount)
    };
    let after_second = port@mode;
    let preserved_second = port@sibling;
    after_first;
    preserved_first;
    after_second;
    preserved_second;
    unit
}
