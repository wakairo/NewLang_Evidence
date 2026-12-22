fn main() -> unit {
    let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};
    let u = loan_write(a) { |w|
        let view = array_span(w);
        let d = loop (i = usize(0)) {
            if (i < len(view)) { let o = replace(element(view, i), u8(0)); continue(i + usize(1)); } else { break unit; }
        };
        d
    };
    let z = loan_read(a) { |r| read(element(array_span(r), usize(3))) };
    assert(z == u8(0));
    unit
}
