struct Beacon_kite { left: u8, right: u8 }

fn main() -> unit {
    let cells_kite = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::Some(u8(73)), Option<u8>::None
    };
    let sink_kite = Beacon_kite { left: u8(11), right: u8(94) };
    loan_read(cells_kite) { |r_kite|
        let observed_kite = match read(array_element(r_kite, usize(2))) {
            None => { u8(51) },
            Some(v_kite) => {
                loan_write(sink_kite@left) { |w_kite|
                    unit
                };
                replace(w_kite, v_kite);
                v_kite
            },
        };
        observed_kite;
        unit
    };
    let after_left_kite = sink_kite@left;
    let after_right_kite = sink_kite@right;
    after_left_kite;
    after_right_kite;
    cells_kite;
    unit
}
