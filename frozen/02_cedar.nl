struct Beacon_cedar { left: u8, right: u8 }

fn main() -> unit {
    let sink_cedar = Beacon_cedar { left: u8(41), right: u8(6) };
    let cells_cedar = Array<Option<u8>,4>{
        Option<u8>::Some(u8(158)), Option<u8>::None,
        Option<u8>::None, Option<u8>::None
    };
    loan_read(cells_cedar) { |r_cedar|
        let observed_cedar = match read(array_element(r_cedar, usize(0))) {
            None => { u8(17) },
            Some(v_cedar) => {
                loan_write(sink_cedar@right) { |w_cedar|
                    replace(w_cedar, v_cedar);
                    unit
                };
                v_cedar
            },
        };
        observed_cedar;
        unit
    };
    let after_left_cedar = sink_cedar@left;
    let after_right_cedar = sink_cedar@right;
    after_left_cedar;
    after_right_cedar;
    cells_cedar;
    unit
}
