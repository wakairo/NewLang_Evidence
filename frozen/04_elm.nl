struct Beacon_elm { left: u8, right: u8 }

fn main() -> unit {
    let cells_elm = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::Some(u8(219)),
        Option<u8>::None, Option<u8>::None
    };
    let sink_elm = Beacon_elm { left: u8(34), right: u8(125) };
    loan_read(cells_elm) { |r_elm|
        let observed_elm = match read(array_element(r_elm, usize(1))) {
            None => { u8(8) },
            Some(v_elm) => {
                loan_write(sink_elm@right) { |w_elm|
                    replace(w_elm, v_elm);
                    unit
                };
                v_elm
            },
        };
        observed_elm;
        unit
    };
    let after_left_elm = sink_elm@left;
    let after_right_elm = sink_elm@right;
    after_left_elm;
    after_right_elm;
    cells_elm;
    unit
}
