struct Attr { stacksize: usize, guardsize: usize, stackaddr: usize }

fn set_stacksize(a: ref<write,Attr>, size: usize) -> i32 {
    if (size < usize(2048)) {
        i32(22)
    } else {
        let over = size - usize(2048);
        if (over > usize(4611686018427387903)) {
            i32(22)
        } else {
            let old_addr = replace(a@stackaddr, usize(0));
            let old_size = replace(a@stacksize, size);
            i32(0)
        }
    }
}

fn main() -> unit {
    let attr = Attr { stacksize: usize(131072), guardsize: usize(8192), stackaddr: usize(7) };
    let kept = loan_write(attr) { |w| w };
    let got = set_stacksize(kept, usize(4096));
    unit
}
