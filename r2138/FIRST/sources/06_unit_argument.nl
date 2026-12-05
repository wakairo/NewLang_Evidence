fn main() -> unit {
    let produced: u8 = unit_observation();
    forward_digit(produced);
}

fn unit_observation() -> u8 {
    return carry_digit(supply_unit(), forward_digit(u8(91)));
}

fn carry_digit(token: unit, value: u8) -> u8 {
    token;
    value
}

fn supply_unit() -> unit {}

fn forward_digit(value: u8) -> u8 {
    value
}
