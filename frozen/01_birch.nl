struct Beacon_birch { left: u8, right: u8 }

fn main() -> unit {
    let cells_birch = Array<Option<u8>,4>{
        Option<u8>::Some(u8(73)), Option<u8>::None,
        Option<u8>::None, Option<u8>::None
    };
    let sink_birch = Beacon_birch { left: u8(11), right: u8(94) };
    loan_read(cells_birch) { |r_birch|
        let observed_birch = match read(array_element(r_birch, usize(2))) {
            None => { u8(73) },
            Some(v_birch) => {
                loan_write(sink_birch@left) { |w_birch|
                    replace(w_birch, v_birch);
                    unit
                };
                v_birch
            },
        };
        observed_birch;
        unit
    };
    let after_left_birch = sink_birch@left;
    let after_right_birch = sink_birch@right;
    after_left_birch;
    after_right_birch;
    cells_birch;
    unit
}
