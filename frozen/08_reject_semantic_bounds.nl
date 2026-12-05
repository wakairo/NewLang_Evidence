struct Beacon_iris { left: u8, right: u8 }

fn main() -> unit {
    let cells_iris = Array<Option<u8>,4>{
        Option<u8>::None, Option<u8>::None,
        Option<u8>::Some(u8(73)), Option<u8>::None
    };
    let sink_iris = Beacon_iris { left: u8(11), right: u8(94) };
    loan_read(cells_iris) { |r_iris|
        let observed_iris = match read(array_element(r_iris, usize(4))) {
            None => { u8(51) },
            Some(v_iris) => {
                loan_write(sink_iris@left) { |w_iris|
                    replace(w_iris, v_iris);
                    unit
                };
                v_iris
            },
        };
        observed_iris;
        unit
    };
    let after_left_iris = sink_iris@left;
    let after_right_iris = sink_iris@right;
    after_left_iris;
    after_right_iris;
    cells_iris;
    unit
}
