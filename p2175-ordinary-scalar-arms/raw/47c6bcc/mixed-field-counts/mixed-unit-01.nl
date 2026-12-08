struct PortState { mode: u8 }

fn choose_mode(destination: ref<write,u8>, branch: bool) -> unit {
    if (branch) {
        replace(destination, u8(79));
        return unit;
    } else {
        replace(destination, u8(88));
        unit
    }
}

fn main() -> unit {
    let port = PortState { mode: u8(12) };
    let small = usize(1);
    let large = usize(4);
    let take_then = small < large;
    let take_else = large < small;
    loan_write(port@mode) { |writer|
        choose_mode(writer, take_then)
    };
    let after_first = port@mode;
    loan_write(port@mode) { |writer|
        choose_mode(writer, take_else)
    };
    let after_second = port@mode;
    after_first;
    after_second;
    unit
}
