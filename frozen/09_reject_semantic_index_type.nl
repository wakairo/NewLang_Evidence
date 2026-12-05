struct Beacon_jade { left: u8, right: u8 }

fn main() -> unit {
    let sink_jade = Beacon_jade { left: u8(11), right: u8(94) };
    let cells_jade = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::Some(u8(73)), Option<u8>::None
    };
    loan_read(cells_jade) { |r_jade|
        let observed_jade = match read(array_element(r_jade, u8(2))) {
            None => { u8(51) },
            Some(v_jade) => {
                loan_write(sink_jade@left) { |w_jade|
                    replace(w_jade, v_jade);
                    unit
                };
                v_jade
            },
        };
        observed_jade;
        unit
    };
    let after_left_jade = sink_jade@left;
    let after_right_jade = sink_jade@right;
    after_left_jade;
    after_right_jade;
    cells_jade;
    unit
}
