struct Reading { stamp: u8, count: u8 }
struct Instance { stamp: u8, count: u8 }
fn read(input: Reading) -> u8 { input@count }
fn main() -> unit {
    let original = Instance{count: u8(71), stamp: u8(194)};
    let result = read(original);
    unit
}
