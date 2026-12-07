struct Ledger<Cell> { code: Cell, tag: u8 }
fn read(input: Ledger<usize>) -> usize {
    let Ledger<usize>{code, tag} = input;
    code
}
fn main() -> unit {
    let value = Ledger<usize>{tag: u8(92), code: usize(315)};
    let used = read(value);
    unit
}
