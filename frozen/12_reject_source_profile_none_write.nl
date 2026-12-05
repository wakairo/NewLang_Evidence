struct Beacon_moss { left: u8, right: u8 }

fn main() -> unit {
    let cells_moss = Array<Option<u8>,4>{
        Option<u8>::Some(u8(73)), Option<u8>::None,
        Option<u8>::None, Option<u8>::None
    };
    let sink_moss = Beacon_moss { left: u8(11), right: u8(94) };
    loan_read(cells_moss) { |r_moss|
        let observed_moss = match read(array_element(r_moss, usize(2))) {
            None => { loan_write(sink_moss@left) { |z_moss| replace(z_moss, u8(51)); unit }; u8(51) },
            Some(v_moss) => {
                loan_write(sink_moss@left) { |w_moss|
                    replace(w_moss, v_moss);
                    unit
                };
                v_moss
            },
        };
        observed_moss;
        unit
    };
    let after_left_moss = sink_moss@left;
    let after_right_moss = sink_moss@right;
    after_left_moss;
    after_right_moss;
    cells_moss;
    unit
}
