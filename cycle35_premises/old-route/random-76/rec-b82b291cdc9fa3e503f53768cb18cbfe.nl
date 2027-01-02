fn main() -> unit {
    let received = Array<Option<u8>,4>{
        Option<u8>::None,
        Option<u8>::None,
        Option<u8>::Some(u8(83)),
        Option<u8>::None
    };
    loan_read(received) { |window|
        read(array_element(window, usize(2)));
        unit
    };
    unit
}
