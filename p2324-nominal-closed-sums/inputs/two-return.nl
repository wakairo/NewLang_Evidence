sum Dispatch { Case00, Case15 }
fn inspect(value: Dispatch) -> usize {
    match value {
        Case15 => { return usize(16); },
        Case00 => { return usize(1); },
    }
}
fn main() -> unit {
    let a = inspect(Dispatch::Case00);
    let b = inspect(Dispatch::Case15);
    assert(a == usize(1));
    assert(b == usize(16));
    unit
}
