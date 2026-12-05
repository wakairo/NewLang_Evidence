struct PacketMode { kind: u8, route: u8 }

fn main() -> unit {
    let lookup = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::Some(u8(53)), Option<u8>::None
    };
    let packet = PacketMode { route: u8(144), kind: u8(37) };
    loan_read(lookup) { |window|
        let decision = match read(array_element(window, usize(2))) {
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
    let active_route = packet@route;
    active_route;
    let source_kind = packet@kind;
    source_kind;
    unit
}
