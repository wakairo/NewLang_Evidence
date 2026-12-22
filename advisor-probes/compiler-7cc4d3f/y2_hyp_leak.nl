sum Msg { Num(usize), Empty, }
fn f(m: ref<read,Msg>, arr: Array<u8,4>) -> u8 {
    let k = match m { Num(p) => { read(p) }, Empty => { usize(0) }, };
    loan_read(arr) { |r| read(element(array_span(r), k)) }
}
fn main() -> unit { let a = Msg::Num(usize(7)); let arr = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let z = loan_read(a) { |r| f(r, arr) }; unit }
