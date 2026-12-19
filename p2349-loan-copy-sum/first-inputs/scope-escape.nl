fn main() -> unit { let bytes = Array<u8,2>{u8(9),u8(173)};
  let leaked = loan_read(bytes) { |root| array_span(root) };
  leaked; unit
}
