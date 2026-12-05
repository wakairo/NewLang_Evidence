struct PacketMode { kind: u8, route: u8 }

fn main() -> unit {
    let packet = PacketMode { route: u8(144), kind: u8(37) };
    let lookup = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::Some(u8(53)), Option<u8>::None
    };
    loan_read(lookup) { |window|
        let decision = match read(array_element(window, usize(3))) {
            None => { u8(19) },
            Some(selected) => {
                loan_write(packet@route) { |dest|
                    replace(dest, selected);
                    unit
                };
                selected
            },
        };
        decision;
        unit
    };
    packet@route;
    packet@kind;
    unit
}
