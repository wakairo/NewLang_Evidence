struct Account {
    number: u32,
    status: u8,
    balance: u64,
    daily_limit: u64,
    sent_today: u64
}

struct Transfer {
    from: u32,
    to: u32,
    amount: u64,
    urgent: bool
}

struct Bank {
    accounts: HeapArray<Account>,
    fee_income: u64
}

struct Failure {
    index: usize,
    reason: u8
}

struct Tally {
    applied: usize,
    moved: u64,
    fees: u64
}

sum Problem {
    UnknownSender,
    UnknownReceiver,
    SameAccount,
    SenderClosed,
    ReceiverClosed,
    ZeroAmount,
    NotEnough,
    OverLimit,
    TooLarge,
}

struct Batch {
    tally: Tally,
    failures: HeapArray<Failure>,
    failure_count: usize
}

fn problem_code(problem: Problem) -> u8 {
    match problem {
        UnknownSender => { u8(1) },
        UnknownReceiver => { u8(2) },
        SameAccount => { u8(3) },
        SenderClosed => { u8(4) },
        ReceiverClosed => { u8(5) },
        ZeroAmount => { u8(6) },
        NotEnough => { u8(7) },
        OverLimit => { u8(8) },
        TooLarge => { u8(9) },
    }
}

fn active() -> u8 { u8(1) }

fn closed() -> u8 { u8(2) }

fn plus(a: u64, b: u64) -> Option<u64> {
    if (a <= u64(18446744073709551615) - b) {
        Option<u64>::Some(a + b)
    } else {
        Option<u64>::None
    }
}

fn open_bank(starting: span<read,Account>) -> Option<Bank> {
    match try_heap_array<Account>(len(starting)) {
        None => { Option<Bank>::None },
        Some(accounts) => {
            let copied = loan_write(accounts) { |w|
                let to = array_span(w);
                if (len(to) == len(starting)) {
                    copy_elements(to, starting);
                    true
                } else {
                    false
                }
            };
            if (copied) {
                Option<Bank>::Some(Bank { accounts: accounts, fee_income: u64(0) })
            } else {
                release_heap(accounts);
                Option<Bank>::None
            }
        },
    }
}

fn close_bank(bank: Bank) -> unit {
    let Bank { accounts, fee_income } = bank;
    release_heap(accounts)
}

fn find_account(accounts: span<read,Account>, number: u32) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(accounts)) {
            let account = read(element(accounts, i));
            if (account@number == number) {
                return Option<usize>::Some(i);
            } else {
                continue(i + usize(1));
            }
        } else {
            return Option<usize>::None;
        }
    }
}

fn fee_for(amount: u64, urgent: bool) -> u64 {
    let share = amount / u64(1000);
    let basic = if (share < u64(50)) {
        u64(50)
    } else {
        if (share > u64(2000)) { u64(2000) } else { share }
    };
    if (urgent) { basic + u64(300) } else { basic }
}

fn check_accounts(sender: Account, receiver: Account) -> Option<Problem> {
    if (sender@number == receiver@number) {
        return Option<Problem>::Some(Problem::SameAccount);
    } else {
    };
    if (sender@status != active()) {
        return Option<Problem>::Some(Problem::SenderClosed);
    } else {
    };
    if (receiver@status != active()) {
        return Option<Problem>::Some(Problem::ReceiverClosed);
    } else {
    };
    Option<Problem>::None
}

fn within_limit(sender: Account, amount: u64) -> bool {
    if (sender@sent_today <= sender@daily_limit) {
        amount <= sender@daily_limit - sender@sent_today
    } else {
        false
    }
}

fn apply_transfer(bank: ref<write,Bank>, transfer: Transfer) -> Result<u64,Problem> {
    let accounts = array_span(bank@accounts);
    let amount = transfer@amount;
    if (amount == u64(0)) {
        return Result<u64,Problem>::Err(Problem::ZeroAmount);
    } else {
    };
    let from_at = match find_account(accounts, transfer@from) {
        None => { return Result<u64,Problem>::Err(Problem::UnknownSender); },
        Some(at) => { at },
    };
    let to_at = match find_account(accounts, transfer@to) {
        None => { return Result<u64,Problem>::Err(Problem::UnknownReceiver); },
        Some(at) => { at },
    };
    if (from_at >= len(accounts) || to_at >= len(accounts)) {
        return Result<u64,Problem>::Err(Problem::UnknownSender);
    } else {
    };
    let sender = read(element(accounts, from_at));
    let receiver = read(element(accounts, to_at));
    match check_accounts(sender, receiver) {
        Some(problem) => { return Result<u64,Problem>::Err(problem); },
        None => { unit },
    };
    if (!within_limit(sender, amount)) {
        return Result<u64,Problem>::Err(Problem::OverLimit);
    } else {
    };
    let fee = fee_for(amount, transfer@urgent);
    let cost = match plus(amount, fee) {
        None => { return Result<u64,Problem>::Err(Problem::TooLarge); },
        Some(c) => { c },
    };
    if (cost > sender@balance) {
        return Result<u64,Problem>::Err(Problem::NotEnough);
    } else {
    };
    let received = match plus(receiver@balance, amount) {
        None => { return Result<u64,Problem>::Err(Problem::TooLarge); },
        Some(b) => { b },
    };
    let sent_today = match plus(sender@sent_today, amount) {
        None => { return Result<u64,Problem>::Err(Problem::TooLarge); },
        Some(s) => { s },
    };
    let income = match plus(read(bank@fee_income), fee) {
        None => { return Result<u64,Problem>::Err(Problem::TooLarge); },
        Some(t) => { t },
    };
    let from_place = element(accounts, from_at);
    let to_place = element(accounts, to_at);
    store(from_place@balance, sender@balance - cost);
    store(from_place@sent_today, sent_today);
    store(to_place@balance, received);
    store(bank@fee_income, income);
    Result<u64,Problem>::Ok(fee)
}

fn capped_sum(a: u64, b: u64) -> u64 {
    match plus(a, b) {
        None => { u64(18446744073709551615) },
        Some(t) => { t },
    }
}

fn run_batch(bank: ref<write,Bank>, transfers: span<read,Transfer>, failures: span<write,Failure>) -> Tally {
    let start = Tally { applied: usize(0), moved: u64(0), fees: u64(0) };
    loop (i = usize(0), failed = usize(0), tally = start) {
        if (i >= len(transfers)) {
            return tally;
        } else {
        };
        let request = read(element(transfers, i));
        match apply_transfer(bank, request) {
            Err(problem) => {
                if (failed < len(failures)) {
                    store(element(failures, failed), Failure { index: i, reason: problem_code(problem) });
                    continue(i + usize(1), failed + usize(1), tally);
                } else {
                    return tally;
                }
            },
            Ok(fee) => {
                if (tally@applied >= len(transfers)) {
                    return tally;
                } else {
                };
                continue(i + usize(1), failed, Tally {
                    applied: tally@applied + usize(1),
                    moved: capped_sum(tally@moved, request@amount),
                    fees: capped_sum(tally@fees, fee)
                });
            },
        }
    }
}

fn process(bank: ref<write,Bank>, transfers: span<read,Transfer>) -> Option<Batch> {
    match try_heap_array<Failure>(len(transfers)) {
        None => { Option<Batch>::None },
        Some(failures) => {
            let tally = loan_write(failures) { |w| run_batch(bank, transfers, array_span(w)) };
            let failed = if (tally@applied <= len(transfers)) {
                len(transfers) - tally@applied
            } else {
                usize(0)
            };
            Option<Batch>::Some(Batch { tally: tally, failures: failures, failure_count: failed })
        },
    }
}

fn close_batch(batch: Batch) -> unit {
    let Batch { tally, failures, failure_count } = batch;
    release_heap(failures)
}

fn total_balance(bank: ref<read,Bank>) -> Option<u64> {
    let accounts = array_span(bank@accounts);
    loop (i = usize(0), sum_so_far = u64(0)) {
        if (i < len(accounts)) {
            let account = read(element(accounts, i));
            match plus(sum_so_far, account@balance) {
                None => { return Option<u64>::None; },
                Some(next) => { continue(i + usize(1), next); },
            }
        } else {
            return Option<u64>::Some(sum_so_far);
        }
    }
}

fn new_account(number: u32, status: u8, balance: u64, daily_limit: u64) -> Account {
    Account {
        number: number,
        status: status,
        balance: balance,
        daily_limit: daily_limit,
        sent_today: u64(0)
    }
}

fn starting_accounts() -> Array<Account,5> {
    Array<Account,5>{
        new_account(u32(1001), active(), u64(500000), u64(300000)),
        new_account(u32(1002), active(), u64(20000), u64(100000)),
        new_account(u32(1003), active(), u64(0), u64(50000)),
        new_account(u32(1004), closed(), u64(7000), u64(50000)),
        new_account(u32(1005), active(), u64(9000000), u64(8000000))
    }
}

fn new_transfer(from: u32, to: u32, amount: u64, urgent: bool) -> Transfer {
    Transfer { from: from, to: to, amount: amount, urgent: urgent }
}

fn good_batch() -> Array<Transfer,4> {
    Array<Transfer,4>{
        new_transfer(u32(1001), u32(1002), u64(120000), false),
        new_transfer(u32(1002), u32(1003), u64(30000), true),
        new_transfer(u32(1005), u32(1001), u64(4000000), false),
        new_transfer(u32(1003), u32(1002), u64(29950), false)
    }
}

fn failing_batch() -> Array<Transfer,4> {
    Array<Transfer,4>{
        new_transfer(u32(1001), u32(1003), u64(100000), true),
        new_transfer(u32(1005), u32(1002), u64(60000), false),
        new_transfer(u32(1003), u32(1002), u64(60000), false),
        new_transfer(u32(1001), u32(1002), u64(1000), false)
    }
}

fn expect_balances(bank: ref<read,Bank>, wanted: span<read,u64>) -> unit {
    let accounts = array_span(bank@accounts);
    loop (i = usize(0)) {
        if (i < len(accounts) && i < len(wanted)) {
            let got = read(element(accounts, i));
            let want = read(element(wanted, i));
            assert(got@balance == want);
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
}

fn expect_failure(batch: ref<read,Batch>, at: usize, index: usize, reason: u8) -> unit {
    let failures = array_span(batch@failures);
    if (at < read(batch@failure_count) && at < len(failures)) {
        let failure = read(element(failures, at));
        assert(failure@index == index);
        assert(failure@reason == reason)
    } else {
        assert(false)
    }
}

fn expect_single_failure(bank: ref<write,Bank>, request: Transfer, reason: u8) -> unit {
    let one = Array<Transfer,1>{request};
    match loan_read(one) { |r| process(bank, array_span(r)) } {
        None => { unit },
        Some(batch) => {
            assert(batch@failure_count == usize(1));
            loan_read(batch) { |b| expect_failure(b, usize(0), usize(0), reason) };
            close_batch(batch)
        },
    }
}

fn check_failures(bank: ref<write,Bank>) -> unit {
    expect_single_failure(bank, new_transfer(u32(9), u32(1001), u64(1), false), u8(1));
    expect_single_failure(bank, new_transfer(u32(1001), u32(9), u64(1), false), u8(2));
    expect_single_failure(bank, new_transfer(u32(1001), u32(1001), u64(1), false), u8(3));
    expect_single_failure(bank, new_transfer(u32(1004), u32(1001), u64(1), false), u8(4));
    expect_single_failure(bank, new_transfer(u32(1001), u32(1004), u64(1), false), u8(5));
    expect_single_failure(bank, new_transfer(u32(1001), u32(1002), u64(0), false), u8(6));
    expect_single_failure(bank, new_transfer(u32(1002), u32(1001), u64(20000), false), u8(7));
}

fn expect_tally(tally: Tally, applied: usize, moved: u64, fees: u64) -> unit {
    assert(tally@applied == applied);
    assert(tally@moved == moved);
    assert(tally@fees == fees);
}

fn check_good(bank: ref<write,Bank>) -> unit {
    let transfers = good_batch();
    match loan_read(transfers) { |r| process(bank, array_span(r)) } {
        None => { unit },
        Some(batch) => {
            expect_tally(batch@tally, usize(4), u64(4179950), u64(2520));
            assert(batch@failure_count == usize(0));
            close_batch(batch)
        },
    };
    let wanted = Array<u64,5>{u64(4278430), u64(200600), u64(100000), u64(7000), u64(4937940)};
    loan_read(wanted) { |r| expect_balances(bank, array_span(r)) };
}

fn check_partial(bank: ref<write,Bank>) -> unit {
    let transfers = failing_batch();
    match loan_read(transfers) { |r| process(bank, array_span(r)) } {
        None => { unit },
        Some(batch) => {
            expect_tally(batch@tally, usize(3), u64(161000), u64(510));
            assert(batch@failure_count == usize(1));
            loan_read(batch) { |b| expect_failure(b, usize(0), usize(2), u8(8)) };
            close_batch(batch)
        },
    };
    let wanted = Array<u64,5>{u64(398550), u64(81000), u64(100000), u64(7000), u64(8939940)};
    loan_read(wanted) { |r| expect_balances(bank, array_span(r)) };
}

fn check_total(bank: ref<read,Bank>, wanted: u64) -> unit {
    match total_balance(bank) {
        None => { assert(false) },
        Some(found) => { assert(found == wanted) },
    }
}

fn main() -> unit {
    let starting = starting_accounts();
    match loan_read(starting) { |r| open_bank(array_span(r)) } {
        None => { unit },
        Some(bank) => {
            loan_read(bank) { |r| check_total(r, u64(9527000)) };
            loan_write(bank) { |w| check_failures(w) };
            loan_write(bank) { |w| check_partial(w) };
            loan_read(bank) { |r| check_total(r, u64(9526490)) };
            loan_write(bank) { |w| check_good(w) };
            loan_read(bank) { |r| check_total(r, u64(9523970)) };
            assert(bank@fee_income == u64(3030));
            close_bank(bank)
        },
    }
}
