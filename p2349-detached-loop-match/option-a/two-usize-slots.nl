fn scan(data: Array<Option<u8>,2>, start: usize) -> u8 {
    loan_read(data) { |original|
        let window = array_span(original);
        let limit = len(window);
        loop (cursor = start, prior = start) {
            if (cursor < limit) {
                let current = read(element(window, cursor));
                let value = match current {
                    Some(payload) => { payload },
                    None => { u8(0) },
                };
                if (value == u8(0) && prior <= cursor) { continue(cursor + usize(1), cursor); } else { break value; }
            } else { break u8(211); }
        }
    }
}

fn main() -> unit {
    let data = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(73))};
    let present = scan(data, usize(0));
    let short = scan(data, usize(2));
    assert(present == u8(73));
    assert(short == u8(211));
    unit
}
