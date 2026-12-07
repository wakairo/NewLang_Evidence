struct Probe { tag: u8, count: u8 }
fn project(value: Probe, other: bool) -> u8 {
    return value@count;
}
fn main() -> unit {
    let origin = Probe{count: u8(208), tag: u8(31)};
    let lower = usize(7);
    let upper = usize(8);
    let mode = lower < upper;
    let selected = project(origin, mode);
    let original_count = origin@count;
    let original_tag = origin@tag;
    let retained = selected;
    unit
}
