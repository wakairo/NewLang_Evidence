fn main() -> unit {
    let scalar = u8(17);
    let scalar_old = loan_write(scalar) { |target| replace(target, u8(73)) };
    let scalar_current = scalar;
    scalar_old;
    scalar_current;
    unit
}
