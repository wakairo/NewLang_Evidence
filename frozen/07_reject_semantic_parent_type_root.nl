struct Beacon_haze { left: u8, right: u8 }

fn main() -> unit {
    let sink_haze = Beacon_haze { left: u8(11), right: u8(94) };
    let cells_haze = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::Some(u8(73)), Option<u8>::None
    };
    loan_read(sink_haze) { |r_haze|
        let observed_haze = match read(array_element(r_haze, usize(2))) {
            None => { u8(51) },
            Some(v_haze) => {
                loan_write(sink_haze@left) { |w_haze|
                    replace(w_haze, v_haze);
                    unit
                };
                v_haze
            },
        };
        observed_haze;
        unit
    };
    let after_left_haze = sink_haze@left;
    let after_right_haze = sink_haze@right;
    after_left_haze;
    after_right_haze;
    cells_haze;
    unit
}
