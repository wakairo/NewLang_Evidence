fn copy_all(dst: span<write,u8>, src: span<read,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(src)) {
            let v = read(element(src, i));
            if (i < len(dst)) {
                store(element(dst, i), v);
                continue(i + usize(1));
            } else { break unit; }
        } else { break unit; }
    }
}

fn main() -> unit {
    let small = Array<u8,1>{u8(0)};
    let large = Array<u8,2>{u8(1), u8(2)};
    loan_write(small) { |d| loan_read(large) { |s| copy_all(array_span(d), array_span(s)) } };
    unit
}
