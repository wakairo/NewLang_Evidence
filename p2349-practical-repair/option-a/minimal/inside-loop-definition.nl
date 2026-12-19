fn inspect(table: Array<Option<u8>,4>, offset: usize) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
        loop (cursor = offset) {
            if (cursor < len(window)) {
                let picked = match read(element(window, cursor)) {
                    Some(value) => { value }, None => { u8(79) }
                };
                break picked;
            } else {
                break u8(11);
            }
        }
    };
    let report = Option<u8>::Some(token);
    match report { Some(value) => { value }, None => { u8(101) } }
}

fn main() -> unit { unit }
