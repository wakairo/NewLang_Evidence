struct Beacon_fir { left: u8, right: u8 }

fn main() -> unit {
    let sink_fir = Beacon_fir { left: u8(34), right: u8(125) };
    let cells_fir = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::None, Option<u8>::None
    };
    loan_read(cells_fir) { |r_fir|
        let observed_fir = match read(array_element(r_fir, usize(1))) {
            None => { u8(8) },
            Some(v_fir) => {
                loan_write(sink_fir@left) { |w_fir|
                    replace(w_fir, v_fir);
                    unit
                };
                v_fir
            },
        };
        observed_fir;
        unit
    };
    let after_left_fir = sink_fir@left;
    let after_right_fir = sink_fir@right;
    after_left_fir;
    after_right_fir;
    cells_fir;
    unit
}
