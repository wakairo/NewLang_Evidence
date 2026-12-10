struct DecodeDestination { mode: u8, marker: u8 }

fn too_short(remaining: usize, requested: usize) -> bool {
    remaining < requested
}

fn main() -> unit {
    let destination = DecodeDestination{mode: u8(62), marker: u8(211)};
    let extent = usize(205);
    let cursor = usize(150);
    let remaining = extent - cursor;
    let width = usize(54);
    let short = too_short(remaining, width);
    let decision = short;
    let displaced = if (decision) {
        return unit;
    } else {
        loan_write(destination@mode) { |slot| let next = { u8(173) }; replace(slot, next) }
    };
    let current = destination@mode;
    let sibling = destination@marker;
    displaced;
    current;
    sibling;
    unit
}
