struct Mark { code: u8 }
fn read(input: Mark) -> u8 { input@code }
fn main() -> unit {
    let item = Mark{code: u8(73)};
    let value = read(item);
    unit
}
