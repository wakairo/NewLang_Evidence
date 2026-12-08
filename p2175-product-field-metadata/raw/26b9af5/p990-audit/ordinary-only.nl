struct Dial990 { pulse: u8, park: u8 }

fn swap_pulse(cell: ref<write,u8>, incoming: u8) -> u8 {
    if (usize(4) == usize(4)) {
        return replace(cell, incoming);
    } else {
        return incoming;
    }
}

fn main() -> unit {
    let right = Dial990 { pulse: u8(121), park: u8(201) };
    let old = loan_write(right@pulse) { |w| swap_pulse(w, u8(37)) };
    let current = right@pulse;
    let sibling = right@park;
    old;
    current;
    sibling;
    unit
}
