struct Function { getter: bool, setter: bool, index: u16 }
fn property_of(f: ref<read,Function>, properties: span<read,u32>) -> Option<u32> {
    let accessor = if (read(f@getter)) { true } else { read(f@setter) };
    if (accessor) { unit } else { return Option<u32>::None; };
    let i = usize(read(f@index));
    if (i < len(properties)) { Option<u32>::Some(read(element(properties, i))) } else { Option<u32>::None }
}
fn main() -> unit {
    let p = Array<u32,2>{u32(7), u32(8)};
    let f = Function { getter: false, setter: false, index: u16(0) };
    let r = loan_read(p) { |x| loan_read(f) { |y| property_of(y, array_span(x)) } };
    unit
}
