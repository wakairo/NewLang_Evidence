fn main()->unit { let a = Array<u8,2>{u8(7),u8(9)}; let b = loan_read(a) { |r| read(r) }; unit }
