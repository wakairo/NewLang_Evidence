export(c) fn r_observe(flag: bool) -> u32 {
    let counter = u32(6);
    loan_write(counter) { |actual|
        let visible = actual;
        let alias = actual;
        let before = read(visible);
        if (flag && before != u32(0)) {
            store(alias, u32(0));
            let later = read(visible);
            u32(24) / later
        } else {
            u32(18)
        }
    }
}
