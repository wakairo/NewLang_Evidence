sum Signal { Keep(u8), Empty }
fn value() -> u8 {
    let values = Array<Signal,1>{Signal::Keep(u8(57))};
    loan_read(values) { |root|
        let window = array_span(root);
        let child = read(element(window, usize(0)));
        match child { Keep(v) => { v }, Empty => { u8(39) } }
    }
}
fn main() -> unit {
    let got = value();
    assert(got == u8(57));
    unit
}
