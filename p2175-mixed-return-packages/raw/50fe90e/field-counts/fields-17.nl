struct PortState { mode: u8, sibling: usize, tag: u8, tag3: u8, tag4: u8, tag5: u8, tag6: u8, tag7: u8, tag8: u8, tag9: u8, tag10: u8, tag11: u8, tag12: u8, tag13: u8, tag14: u8, tag15: u8, tag16: u8 }

fn choose_mode(destination: ref<write,u8>, branch: bool) -> u8 {
    if (branch) {
        let old = replace(destination, u8(79));
        return old;
    } else {
        let old = replace(destination, u8(88));
        return old;
    }
}

fn main() -> unit {
    let port = PortState { mode: u8(12), sibling: usize(95), tag: u8(7), tag3: u8(7), tag4: u8(7), tag5: u8(7), tag6: u8(7), tag7: u8(7), tag8: u8(7), tag9: u8(7), tag10: u8(7), tag11: u8(7), tag12: u8(7), tag13: u8(7), tag14: u8(7), tag15: u8(7), tag16: u8(7) };
    let small = usize(1);
    let large = usize(4);
    let take_then = small < large;
    let take_else = large < small;
    let first = loan_write(port@mode) { |writer|
        choose_mode(writer, take_then)
    };
    let after_first = port@mode;
    let preserved_first = port@sibling;
    let second = loan_write(port@mode) { |writer|
        choose_mode(writer, take_else)
    };
    let after_second = port@mode;
    let preserved_second = port@sibling;
    first;
    after_first;
    preserved_first;
    second;
    after_second;
    preserved_second;
    unit
}
