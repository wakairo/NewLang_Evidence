struct Route { neighbour: u8, value: u8 }

fn main() -> unit {
    let cell = Route{neighbour: u8(211), value: u8(67)};
    let final = usize(120);
    let consumed = usize(91);
    let left = final - consumed;
    let width = usize(28);
    let previous = if (left < width) {
        { { return unit; } }
    } else {
        loan_write(cell@value) { |target| replace(target, u8(181)) }
    };
    let current = cell@value;
    let sibling = cell@neighbour;
    previous;
    current;
    sibling;
    unit
}
