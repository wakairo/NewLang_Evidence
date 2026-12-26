fn main() -> unit { let a = Array<u8,2>{u8(1),u8(2)}; consume_array(a, { |v: u8| unit }); unit }
