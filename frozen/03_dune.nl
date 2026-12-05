struct Beacon_dune { left: u8, right: u8 }

fn main() -> unit {
    let sink_dune = Beacon_dune { left: u8(41), right: u8(6) };
    let cells_dune = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::Some(u8(158)),
        Option<u8>::None, Option<u8>::None
    };
    loan_read(cells_dune) { |r_dune|
        let observed_dune = match read(array_element(r_dune, usize(3))) {
            None => { u8(17) },
            Some(v_dune) => {
                loan_write(sink_dune@right) { |w_dune|
                    replace(w_dune, v_dune);
                    unit
                };
                v_dune
            },
        };
        observed_dune;
        unit
    };
    let after_left_dune = sink_dune@left;
    let after_right_dune = sink_dune@right;
    after_left_dune;
    after_right_dune;
    cells_dune;
    unit
}
