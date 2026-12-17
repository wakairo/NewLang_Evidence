struct Measurement { divisor: usize }

fn main() -> unit {
    separate_value(usize(6), usize(0));
    updated_value(usize(6));
    return unit;
}

fn separate_value(d: usize, other: usize) -> usize {
    assert(d != usize(0));
    return usize(42) / other;
}

fn updated_value(d: usize) -> usize {
    let sample = Measurement { divisor: d };
    assert(sample@divisor != usize(0));
    loan_write(sample@divisor) { |w|
        store(w, usize(0));
    };
    let current = sample@divisor;
    return usize(42) / current;
}
