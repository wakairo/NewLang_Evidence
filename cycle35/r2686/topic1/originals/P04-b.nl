fn read_beacon(p: ptr<u32>) -> u32 {
    loan_read_ptr(p) { |borrowed| read(borrowed) }
}

export(c) fn r_observe(flag: bool) -> u32 {
    let beacon = if (flag) {
        u32(156)
    } else {
        u32(147)
    };
    let p = loan_read(beacon) { |borrowed| ptr_from_ref(borrowed) };
    loop (again = flag) {
        let current = read_beacon(p);
        if (again) {
            continue(false);
        } else {
            break current;
        }
    }
}
