struct Beacon_amber { left: u8, right: u8 }

fn main() -> unit {
    let cells_amber = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::Some(u8(73)), Option<u8>::None
    };
    let sink_amber = Beacon_amber { left: u8(11), right: u8(94) };
    loan_read(cells_amber) { |r_amber|
        let observed_amber = match read(array_element(r_amber, usize(2))) {
            None => { u8(73) },
            Some(v_amber) => {
                loan_write(sink_amber@left) { |w_amber|
                    replace(w_amber, v_amber);
                    unit
                };
                v_amber
            },
        };
        observed_amber;
        unit
    };
    let after_left_amber = sink_amber@left;
    let after_right_amber = sink_amber@right;
    after_left_amber;
    after_right_amber;
    cells_amber;
    unit
}
