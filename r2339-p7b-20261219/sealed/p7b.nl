fn length_of_empty(formal: Array<u16,0>) -> usize {
    loan_read(formal) { |r|
        let complete = array_span(r);
        let boundary = len(complete);
        let empty_tail = subspan(complete, boundary, usize(0));
        len(empty_tail)
    }
}

fn main() -> unit {
    let orig = Array<u16,0>{};
    let observed = length_of_empty(orig);
    assert(observed == usize(0));
}
