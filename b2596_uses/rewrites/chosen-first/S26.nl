fn find_account(accounts: span<read,Account>, id: u32) -> Option<usize> {
    loop (left = len(accounts), found = Option<usize>::None) {
        if (left == usize(0)) { return found; } else { };
        let at = left - usize(1);
        assert(at < len(accounts));
        let Account { id: other, balance } = read(element(accounts, at));
        continue(at, if (other == id) { Option<usize>::Some(at) } else { found });
    }
}
fn is_done(o: Outcome) -> bool {
    match o { Done(x) => { true }, NoAccount(x) => { false }, Short(x) => { false }, TooLarge => { false }, SameAccount => { false }, }
}
fn transfer(accounts: span<write,Account>, from: u32, to: u32, amount: u64) -> Outcome {
    if (from == to) { return Outcome::SameAccount; } else { };
    let taken = withdraw(accounts, from, amount);
    if (!is_done(taken)) { return taken; } else { };
    let given = deposit(accounts, to, amount);
    if (!is_done(given)) { deposit(accounts, from, amount); } else { };
    given
}
