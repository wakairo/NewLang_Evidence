sum Signal { Keep(u8), Empty }
fn value(values: Array<Signal,1>) -> u8 {
    loan_read(values) { |root|
        let window = array_span(root);
        let child = read(element(window, usize(0)));
        match child { Keep(v) => { v }, Empty => { u8(39) } }
    }
}
fn main() -> unit {
    let values = Array<Signal,1>{Signal::Keep(u8(57))};
    let got = value(values);
    assert(got == u8(57));
    unit
}
