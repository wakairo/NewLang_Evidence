struct Dial { setting: u8, marker: u8 }

fn main() -> unit {
    let dial = Dial{setting: u8(39), marker: u8(226)};
    let previous = loan_write(dial@setting) { |slot| replace(slot, u8(171)) };
    let current = dial@setting;
    let sibling = dial@marker;
    let old_copy = previous;
    unit
}
