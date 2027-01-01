fn main() -> unit {
    let a = Array<Option<u8>,4>{Option<u8>::None,Option<u8>::Some(u8(3)),Option<u8>::None,Option<u8>::None};
    loan_read(a) { |r| let s = array_span(r); match read(element(s, usize(1))) { None => { u8(0) }, Some(k) => { k }, }; unit };
    unit
}
