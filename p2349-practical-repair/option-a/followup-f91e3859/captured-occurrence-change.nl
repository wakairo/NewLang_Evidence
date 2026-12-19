sum Record { Data(u8), Blank }

fn scan(table: Array<Record,2>, start: usize) -> u8 {
    let captured = Record::Data(u8(29));
    let result = loan_read(table) { |original|
        let slice = array_span(original);
        let extent = len(slice);
        loop (position = start) {
            if (position < extent) {
                let packet = read(element(slice, usize(1)));
                let octet = match packet {
                    Data(value) => { value },
                    Blank => { u8(93) },
                };
                if (octet == u8(0)) {
                    let previous = loan_write(captured) { |slot|
                        replace(slot, Record::Blank)
                    };
                    previous;
                    continue(position + usize(1));
                } else {
                    break octet;
                }
            } else {
                break u8(17);
            }
        }
    };
    let report = Record::Data(result);
    match report {
        Data(value) => { value },
        Blank => { u8(113) },
    }
}

fn main() -> unit {
    let zero = Array<Record,2>{Record::Data(u8(101)), Record::Data(u8(0))};
    let data = Array<Record,2>{Record::Data(u8(102)), Record::Data(u8(58))};
    let blank = Array<Record,2>{Record::Data(u8(103)), Record::Blank};
    let padded = scan(zero, usize(0));
    let found = scan(data, usize(0));
    let absent = scan(blank, usize(0));
    assert(padded == u8(17));
    assert(found == u8(58));
    assert(absent == u8(93));
    unit
}
