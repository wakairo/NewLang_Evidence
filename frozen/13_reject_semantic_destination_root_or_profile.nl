struct Beacon_nova { left: u8, right: u8 }

fn main() -> unit {
    let sink_nova = Beacon_nova { left: u8(11), right: u8(94) };
    let cells_nova = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::Some(u8(73)), Option<u8>::None
    };
    loan_read(cells_nova) { |r_nova|
        let observed_nova = match read(array_element(r_nova, usize(2))) {
            None => { u8(51) },
            Some(v_nova) => {
                loan_write(cells_nova@left) { |w_nova|
                    replace(w_nova, v_nova);
                    unit
                };
                v_nova
            },
        };
        observed_nova;
        unit
    };
    let after_left_nova = sink_nova@left;
    let after_right_nova = sink_nova@right;
    after_left_nova;
    after_right_nova;
    cells_nova;
    unit
}
