struct Mark { code: u8, side: u8, stamp: u8 }
fn read(input: Mark) -> u8 { input@stamp }
fn main() -> unit {
    let item = Mark{stamp: u8(173), code: u8(73), side: u8(18)};
    let value = read(item);
    unit
}
