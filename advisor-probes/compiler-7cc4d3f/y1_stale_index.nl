sum Msg { Num(usize), Empty, }
fn put(p: ref<write,usize>) -> usize { replace(p, usize(9)) }
fn main() -> unit {
    let a = Msg::Num(usize(1));
    let arr = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};
    let o = loan_write(a) { |w| match w { Num(p) => { put(p) }, Empty => { usize(0) }, } };
    match a { Num(i) => { let z = loan_read(arr) { |r| read(element(array_span(r), i)) }; }, Empty => { unit }, };
    unit
}
