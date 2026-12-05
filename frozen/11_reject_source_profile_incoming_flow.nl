struct Beacon_larch { left: u8, right: u8 }

fn main() -> unit {
    let sink_larch = Beacon_larch { left: u8(11), right: u8(94) };
    let cells_larch = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::Some(u8(73)), Option<u8>::None
    };
    loan_read(cells_larch) { |r_larch|
        let observed_larch = match read(array_element(r_larch, usize(2))) {
            None => { u8(51) },
            Some(v_larch) => {
                loan_write(sink_larch@left) { |w_larch|
                    replace(w_larch, u8(201));
                    unit
                };
                v_larch
            },
        };
        observed_larch;
        unit
    };
    let after_left_larch = sink_larch@left;
    let after_right_larch = sink_larch@right;
    after_left_larch;
    after_right_larch;
    cells_larch;
    unit
}
