struct PortState { mode: u8, sibling: usize, field_2: u8, field_3: u8, field_4: u8, field_5: u8, field_6: u8, field_7: u8, field_8: u8, field_9: u8, field_10: u8, field_11: u8, field_12: u8, field_13: u8, field_14: u8, field_15: u8, field_16: u8 }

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
    let port = PortState { mode: u8(12), sibling: usize(95), field_2: u8(20), field_3: u8(21), field_4: u8(22), field_5: u8(23), field_6: u8(24), field_7: u8(25), field_8: u8(26), field_9: u8(27), field_10: u8(28), field_11: u8(29), field_12: u8(30), field_13: u8(31), field_14: u8(32), field_15: u8(33), field_16: u8(34) };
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
