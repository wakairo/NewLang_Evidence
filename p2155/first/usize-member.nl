struct Ticket { code: usize, tag: u8 }
fn read(input: Ticket) -> usize { input@code }
fn main() -> unit {
    let item = Ticket{tag: u8(33), code: usize(1029)};
    let value = read(item);
    unit
}
