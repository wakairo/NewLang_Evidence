fn scan(input: Array<Option<u8>,1>) -> u8 {
    loan_read(input) { |root|
        let view = array_span(root);
        loop (index = usize(0)) {
            if (index < len(view)) {
                let cell = read(element(view, index));
                let byte = match cell {
                    Some(payload) => { payload },
                    None => { u8(0) },
                };
                if (byte == u8(0)) { continue(index + usize(1)); } else { break byte; }
            } else { break u8(0); }
        }
    }
}

fn main() -> unit {
    let value = scan(Array<Option<u8>,1>{Option<u8>::Some(u8(83))});
    assert(value == u8(83));
    unit
}
