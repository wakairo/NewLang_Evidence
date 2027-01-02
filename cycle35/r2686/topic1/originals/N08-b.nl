fn use_current(visible: ref<write,u32>, alias: ref<write,u32>, flag: bool) -> u32 {
    let before = read(visible);
    if (flag && before != u32(0)) {
        store(alias, u32(0));
        let later = read(visible);
        u32(24) / later
    } else {
        u32(18)
    }
}

export(c) fn r_observe(flag: bool) -> u32 {
    let counter = u32(6);
    loan_write(counter) { |actual|
        use_current(actual, actual, flag)
    }
}
