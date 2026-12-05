struct Beacon_gale { left: u8, right: u8 }

fn main() -> unit {
    let cells_gale = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::Some(u8(73)), Option<u8>::None
    };
    loan_read(cells_gale) { |r_gale|
        let observed_gale = match read(array_element(r_gale, usize(2))) {
            None => { u8(51) },
            Some(v_gale) => {
                loan_write(sink_gale@left) { |w_gale|
                    replace(w_gale, v_gale);
                    unit
                };
                v_gale
            },
        };
        observed_gale;
        unit
    };
    let after_left_gale = sink_gale@left;
    let after_right_gale = sink_gale@right;
    after_left_gale;
    after_right_gale;
    cells_gale;
    let sink_gale = Beacon_gale { left: u8(11), right: u8(94) };
    unit
}
