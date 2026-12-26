fn property_index(getter: bool, setter: bool, index: u16) -> Option<u16> { if (getter || setter) { Option<u16>::Some(index) } else { Option<u16>::None } }
fn property(getter: bool, setter: bool, index: u16, props: span<read,u32>) -> u32 { let i = usize(property_index(getter, setter, index)); if (i < len(props)) { read(element(props, i)) } else { u32(0) } }
fn main() -> unit { let p = Array<u32,2>{u32(7), u32(8)}; let r = loan_read(p) { |x| property(true, false, u16(1), array_span(x)) }; unit }
