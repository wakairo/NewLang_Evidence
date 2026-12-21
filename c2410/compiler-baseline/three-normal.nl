struct Dial { reading: u8, sibling: u8 }
sum Path { Early, Middle, Later }
fn relay(dest: ref<write,u8>, which: Path, incoming: Dial) -> u8 {
    let old = match which {
        Early => { let d = replace(dest, incoming@reading); d },
        Middle => { let d = replace(dest, u8(5)); d },
        Later => { let d = replace(dest, incoming@sibling); d },
    };
    old
}
fn main() -> unit {
    let dest = Dial { reading: u8(23), sibling: u8(27) };
    let incoming = Dial { reading: u8(33), sibling: u8(37) };
    let first = loan_write(dest@reading) { |w| relay(w, Path::Middle, incoming) };
    assert(first == u8(23));
    assert(dest@reading == u8(5));
    unit
}
