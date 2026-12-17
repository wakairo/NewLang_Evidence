fn main() -> unit {
    let cell = usize(2);
    loop () {
        loan_write(cell) { |w| continue(); };
        break unit;
    }
}
