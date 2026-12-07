struct Ticket { code: u8, allowed: bool }
fn read(input: Ticket) -> u8 { input@code }
fn main() -> unit {
    let lo = usize(2);
    let hi = usize(3);
    let choice = lo < hi;
    let item = Ticket{allowed: choice, code: u8(77)};
    let value = read(item);
    unit
}
