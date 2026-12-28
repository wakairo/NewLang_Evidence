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

struct Undo {
    from_at: usize,
    to_at: usize,
    amount: u64,
    fee: u64
}

struct Stop {
    index: usize,
    reason: u8,
    undone: usize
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

sum Batch {
    Completed(Tally),
    Aborted(Stop),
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

fn apply_transfer(bank: ref<write,Bank>, transfer: Transfer) -> Result<Undo,Problem> {
    let accounts = array_span(bank@accounts);
    let amount = transfer@amount;
    if (amount == u64(0)) {
        return Result<Undo,Problem>::Err(Problem::ZeroAmount);
    } else {
    };
    let from_at = match find_account(accounts, transfer@from) {
        None => { return Result<Undo,Problem>::Err(Problem::UnknownSender); },
        Some(at) => { at },
    };
    let to_at = match find_account(accounts, transfer@to) {
        None => { return Result<Undo,Problem>::Err(Problem::UnknownReceiver); },
        Some(at) => { at },
    };
    if (from_at >= len(accounts) || to_at >= len(accounts)) {
        return Result<Undo,Problem>::Err(Problem::UnknownSender);
    } else {
    };
    let sender = read(element(accounts, from_at));
    let receiver = read(element(accounts, to_at));
    match check_accounts(sender, receiver) {
        Some(problem) => { return Result<Undo,Problem>::Err(problem); },
        None => { unit },
    };
    if (!within_limit(sender, amount)) {
        return Result<Undo,Problem>::Err(Problem::OverLimit);
    } else {
    };
    let fee = fee_for(amount, transfer@urgent);
    let cost = match plus(amount, fee) {
        None => { return Result<Undo,Problem>::Err(Problem::TooLarge); },
        Some(c) => { c },
    };
    if (cost > sender@balance) {
        return Result<Undo,Problem>::Err(Problem::NotEnough);
    } else {
    };
    let received = match plus(receiver@balance, amount) {
        None => { return Result<Undo,Problem>::Err(Problem::TooLarge); },
        Some(b) => { b },
    };
    let sent_today = match plus(sender@sent_today, amount) {
        None => { return Result<Undo,Problem>::Err(Problem::TooLarge); },
        Some(s) => { s },
    };
    let income = match plus(read(bank@fee_income), fee) {
        None => { return Result<Undo,Problem>::Err(Problem::TooLarge); },
        Some(t) => { t },
    };
    let from_place = element(accounts, from_at);
    let to_place = element(accounts, to_at);
    store(from_place@balance, sender@balance - cost);
    store(from_place@sent_today, sent_today);
    store(to_place@balance, received);
    store(bank@fee_income, income);
    Result<Undo,Problem>::Ok(Undo { from_at: from_at, to_at: to_at, amount: amount, fee: fee })
}

fn undo_one(bank: ref<write,Bank>, entry: Undo) -> bool {
    let accounts = array_span(bank@accounts);
    if (entry@from_at >= len(accounts) || entry@to_at >= len(accounts)) {
        return false;
    } else {
    };
    let from_place = element(accounts, entry@from_at);
    let to_place = element(accounts, entry@to_at);
    let received = read(to_place@balance);
    let income = read(bank@fee_income);
    let sent = read(from_place@sent_today);
    if (received < entry@amount || income < entry@fee || sent < entry@amount) {
        return false;
    } else {
    };
    let cost = match plus(entry@amount, entry@fee) {
        None => { return false; },
        Some(c) => { c },
    };
    let refunded = match plus(read(from_place@balance), cost) {
        None => { return false; },
        Some(b) => { b },
    };
    store(to_place@balance, received - entry@amount);
    store(from_place@balance, refunded);
    store(from_place@sent_today, sent - entry@amount);
    store(bank@fee_income, income - entry@fee);
    true
}

fn undo_back(bank: ref<write,Bank>, log: span<read,Undo>) -> usize {
    loop (left = len(log), undone = usize(0)) {
        if (left > usize(0) && left <= len(log) && undone < len(log)) {
            let at = left - usize(1);
            if (undo_one(bank, read(element(log, at)))) {
                continue(at, undone + usize(1));
            } else {
                return undone;
            }
        } else {
            return undone;
        }
    }
}

fn run_batch(bank: ref<write,Bank>, transfers: span<read,Transfer>, log: span<write,Undo>) -> Batch {
    loop (i = usize(0), moved = u64(0), fees = u64(0)) {
        if (i >= len(transfers) || i >= len(log)) {
            return Batch::Completed(Tally { applied: i, moved: moved, fees: fees });
        } else {
        };
        match apply_transfer(bank, read(element(transfers, i))) {
            Err(problem) => {
                let undone = undo_back(bank, subspan(log, usize(0), i));
                return Batch::Aborted(Stop {
                    index: i,
                    reason: problem_code(problem),
                    undone: undone
                });
            },
            Ok(entry) => {
                store(element(log, i), entry);
                let moved_now = match plus(moved, entry@amount) {
                    None => { u64(18446744073709551615) },
                    Some(t) => { t },
                };
                let fees_now = match plus(fees, entry@fee) {
                    None => { u64(18446744073709551615) },
                    Some(t) => { t },
                };
                continue(i + usize(1), moved_now, fees_now);
            },
        }
    }
}

fn process(bank: ref<write,Bank>, transfers: span<read,Transfer>) -> Option<Batch> {
    match try_heap_array<Undo>(len(transfers)) {
        None => { Option<Batch>::None },
        Some(log) => {
            let result = loan_write(log) { |w| run_batch(bank, transfers, array_span(w)) };
            release_heap(log);
            Option<Batch>::Some(result)
        },
    }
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

fn expect_single_failure(bank: ref<write,Bank>, request: Transfer, reason: u8) -> unit {
    let one = Array<Transfer,1>{request};
    match loan_read(one) { |r| process(bank, array_span(r)) } {
        None => { unit },
        Some(batch) => {
            match batch {
                Completed(_) => { assert(false) },
                Aborted(stop) => {
                    assert(stop@reason == reason);
                    assert(stop@undone == usize(0))
                },
            }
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

fn check_good(bank: ref<write,Bank>) -> unit {
    let batch = good_batch();
    match loan_read(batch) { |r| process(bank, array_span(r)) } {
        None => { unit },
        Some(result) => {
            match result {
                Aborted(_) => { assert(false) },
                Completed(tally) => {
                    assert(tally@applied == usize(4));
                    assert(tally@moved == u64(4179950));
                    assert(tally@fees == u64(2520))
                },
            }
        },
    };
    let wanted = Array<u64,5>{u64(4379880), u64(139600), u64(0), u64(7000), u64(4998000)};
    loan_read(wanted) { |r| expect_balances(bank, array_span(r)) };
}

fn check_rollback(bank: ref<write,Bank>) -> unit {
    let batch = failing_batch();
    match loan_read(batch) { |r| process(bank, array_span(r)) } {
        None => { unit },
        Some(result) => {
            match result {
                Completed(_) => { assert(false) },
                Aborted(stop) => {
                    assert(stop@index == usize(2));
                    assert(stop@reason == u8(8));
                    assert(stop@undone == usize(2))
                },
            }
        },
    };
    let wanted = Array<u64,5>{u64(500000), u64(20000), u64(0), u64(7000), u64(9000000)};
    loan_read(wanted) { |r| expect_balances(bank, array_span(r)) };
    let income = read(bank@fee_income);
    assert(income == u64(0));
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
            loan_write(bank) { |w| check_rollback(w) };
            loan_read(bank) { |r| check_total(r, u64(9527000)) };
            loan_write(bank) { |w| check_good(w) };
            loan_read(bank) { |r| check_total(r, u64(9524480)) };
            assert(bank@fee_income == u64(2520));
            close_bank(bank)
        },
    }
}
