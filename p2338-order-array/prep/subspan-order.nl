fn main() -> unit {
    let input = Array<u8,2>{u8(21), u8(93)};
    let offset = usize(0);
    let picked = loan_read(input) { |root|
        let whole = array_span(root);
        let window = subspan(whole, offset, {
            loan_write(offset) { |target| store(target, usize(1)) };
            usize(1)
        });
        read(element(window, usize(0)))
    };
    assert(picked == u8(21));
    assert(offset == usize(1));
    unit
}
