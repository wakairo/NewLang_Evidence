fn routing_byte(count: usize) -> u8 {
    if (count < usize(60)) { u8(23) } else { u8(167) }
}

fn wide_routing_byte(code: u8) -> usize {
    let wide = usize(code);
    wide
}

fn main() -> unit {
    let demand = usize(64);
    let octet = routing_byte(demand);
    let widened = wide_routing_byte(octet);
    let lane = if (widened >= usize(84)) { usize(4097) } else { usize(73) };
    let delivered = lane;
    unit
}
