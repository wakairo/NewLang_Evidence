struct Dial { setting: u8, marker: u8 }

fn main() -> unit {
    let scalar = u8(17);
    let dial = Dial{setting: u8(39), marker: u8(226)};
    loan_write(scalar) { |outer|
        loan_write(dial@setting) { |inner|
            let scalar_old = replace(outer, u8(73));
            let field_old = replace(inner, u8(171));
            scalar_old;
            field_old;
            unit
        };
        unit
    };
    let scalar_current = scalar;
    let current = dial@setting;
    let sibling = dial@marker;
    scalar_current;
    current;
    sibling;
    unit
}
