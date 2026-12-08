struct Reading { code: u8, count: usize }
struct Port { mode: Reading, tag: u8 }

fn choose_mode(destination: ref<write,Reading>, choose: bool) -> u8 {
    if (choose) {
        let old = replace(destination, Reading { code: u8(79), count: usize(19) });
        return old@code;
    } else {
        return u8(61);
    }
}

fn main() -> unit {
    let port = Port { mode: Reading { code: u8(12), count: usize(31) }, tag: u8(7) };
    let choose = usize(1) < usize(4);
    let old = loan_write(port@mode) { |writer| choose_mode(writer, choose) };
    let current = port@mode;
    let tag = port@tag;
    old;
    current;
    tag;
    unit
}
