struct Port { mode: byte, sibling: usize, tag: u8 }

fn choose_mode(destination: ref<write,byte>, choose: bool, first: byte, second: byte) -> byte {
    if (choose) {
        let old = replace(destination, first);
        return old;
    } else {
        let old = replace(destination, second);
        return old;
    }
}

fn main() -> unit {
    let a = u8(12);
    let b = u8(79);
    let c = u8(88);
    let initial = byte(a);
    let first = byte(b);
    let second = byte(c);
    let port = Port { mode: initial, sibling: usize(95), tag: u8(7) };
    let choose = usize(1) < usize(4);
    let old = loan_write(port@mode) { |writer| choose_mode(writer, choose, first, second) };
    let current = port@mode;
    let sibling = port@sibling;
    old;
    current;
    sibling;
    unit
}
