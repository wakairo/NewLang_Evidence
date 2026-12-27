// Money that is shared between accounts. An account can stand on both sides.
struct Account { money: u64, parts: u64, moves: u32 }
sum Move { Done(u64), TooMuch, NoParts }

fn least(a: u64, b: u64) -> u64 { if (a < b) { a } else { b } }

fn count_move(a: ref<write,Account>) -> unit {
    let n = read(a@moves);
    if (n < u32(4294967295)) { store(a@moves, n + u32(1)); } else { unit }
}

// The money is taken out before it is put in, so that one account can be both.
fn move(from: ref<write,Account>, to: ref<write,Account>, amount: u64) -> Move {
    let have = read(from@money);
    if (amount > have) { return Move::TooMuch; } else { unit };
    store(from@money, have - amount);
    let there = read(to@money);
    if (there > { u64(18446744073709551615) - amount }) {
        store(from@money, have);
        return Move::TooMuch;
    } else { unit };
    store(to@money, there + amount);
    count_move(from);
    Move::Done(amount)
}

// Gives each part of the receiver the same amount, and clears the parts of the giver.
fn share(from: ref<write,Account>, to: ref<write,Account>) -> Move {
    let have = read(from@money);
    store(from@parts, u64(0));
    let parts = read(to@parts);
    if (parts == u64(0)) { return Move::NoParts; } else { unit };
    let each = have / parts;
    move(from, to, least(each, have))
}

fn between(accounts: span<write,Account>, a: usize, b: usize, amount: Option<u64>) -> Move {
    if (a >= len(accounts) || b >= len(accounts)) { return Move::TooMuch; } else { unit };
    match amount {
        Some(n) => { move(element(accounts, a), element(accounts, b), n) },
        None => { share(element(accounts, a), element(accounts, b)) },
    }
}

fn load(accounts: span<write,Account>, money: span<read,u64>, parts: span<read,u64>) -> unit {
    loop (i = usize(0)) {
        if (i >= len(accounts) || i >= len(money) || i >= len(parts)) { return unit; } else { unit };
        store(element(accounts, i), Account { money: read(element(money, i)), parts: read(element(parts, i)), moves: u32(0) });
        continue(i + usize(1));
    }
}
fn save(accounts: span<read,Account>, money: span<write,u64>) -> u64 {
    loop (i = usize(0), moves = u64(0)) {
        if (i >= len(accounts) || i >= len(money)) { return moves; } else { unit };
        let a = element(accounts, i);
        store(element(money, i), read(a@money));
        assert(moves <= u64(1000000000000));
        continue(i + usize(1), moves + u64(read(a@moves)));
    }
}

// orders holds three numbers for each move: from, to and the amount; 0 stands for a share.
fn all_moves(accounts: span<write,Account>, orders: span<read,u64>) -> usize {
    loop (i = usize(0), refused = usize(0)) {
        if (i >= len(orders)) { return refused; } else { unit };
        if ({ len(orders) - i } < usize(3)) { return refused; } else { unit };
        let o = subspan(orders, i, usize(3));
        let a = read(element(o, usize(0)));
        let b = read(element(o, usize(1)));
        let n = read(element(o, usize(2)));
        if (a > u64(1000000) || b > u64(1000000)) { return refused; } else { unit };
        let amount = if (n == u64(0)) { Option<u64>::None } else { Option<u64>::Some(n) };
        let bad = match between(accounts, usize(a), usize(b), amount) { Done(_) => { false }, TooMuch => { true }, NoParts => { true }, };
        assert(refused < usize(1000000000));
        continue(i + usize(3), if (bad) { refused + usize(1) } else { refused });
    }
}

// The result is the number of the refused orders; 2^64 - 1 is no memory.
export(c) fn shares(nonnull money: span<write,u64>, nonnull parts: span<read,u64>, nonnull orders: span<read,u64>, nonnull moves: ref<write,u64>) -> usize {
    match try_heap_array<Account>(len(money)) {
        None => { usize(18446744073709551615) },
        Some(room) => {
            let refused = loan_write(room) { |w|
                let accounts = array_span(w);
                load(accounts, money, parts);
                let refused = all_moves(accounts, orders);
                store(moves, save(accounts, money));
                refused
            };
            release_heap(room);
            refused
        },
    }
}
