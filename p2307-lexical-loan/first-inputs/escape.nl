fn main() -> unit {
    let cell = u8(7);
    let outside = loan_write(cell) { |slot| slot };
    outside;
    unit
}
