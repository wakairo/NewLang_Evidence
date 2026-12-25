fn blanks(modes: bool, owners: bool, vertical: bool, context: bool, uwidth: u32, gwidth: u32, level: u32) -> u32 {
    if (uwidth > u32(1000000)) { return u32(0); } else { unit };
    if (gwidth > u32(1000000)) { return u32(0); } else { unit };
    if (level > u32(1000000)) { return u32(0); } else { unit };
    let a = if (modes) { u32(10) } else { u32(1) };
    let names = uwidth + gwidth;
    let own = if (owners) { names + u32(2) } else { u32(0) };
    let v = if (vertical) { u32(0) } else { u32(1) };
    let x = if (context) { u32(0) } else { u32(1) };
    let b = a + own;
    let c = b + v;
    let d = c + x;
    let e = level * u32(2);
    d + e
}
fn main() -> unit {
    let r = blanks(true, true, false, false, u32(4), u32(4), u32(1));
    unit
}
