fn main() -> unit {
    let queue = Array<Option<u8>,4>{
        Option<u8>::None,
        Option<u8>::None,
        Option<u8>::None,
        Option<u8>::None
    };
    loan_read(queue) { |borrowed|
        read(array_element(borrowed, usize(1)));
    };
    unit
}
