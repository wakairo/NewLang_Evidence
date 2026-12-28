struct Token {
    kind: u8,
    start: usize,
    count: usize,
    value: i64
}

struct Step {
    code: u8,
    value: i64,
    slot: usize,
    at: usize
}

struct Pending {
    kind: u8,
    at: usize
}

struct Symbol {
    start: usize,
    count: usize,
    value: i64,
    known: bool
}

struct Answer {
    good: bool,
    value: i64,
    code: u8,
    at: usize
}

struct Trouble {
    code: u8,
    at: usize
}

struct Machine {
    tokens: HeapArray<Token>,
    token_count: usize,
    steps: HeapArray<Step>,
    step_count: usize,
    pending: HeapArray<Pending>,
    pending_count: usize,
    stack: HeapArray<i64>,
    depth: usize,
    symbols: HeapArray<Symbol>,
    symbol_count: usize
}

sum Fault {
    BadCharacter,
    NumberTooLarge,
    MissingOperand,
    MissingOperator,
    Unbalanced,
    UnknownName,
    DivideByZero,
    Overflow,
    NoRoom,
}

sum Check {
    Fine,
    Broken(Trouble),
}

sum Evaluated {
    Number(i64),
    Stopped(Trouble),
}

fn fault_code(fault: Fault) -> u8 {
    match fault {
        BadCharacter => { u8(1) },
        NumberTooLarge => { u8(2) },
        MissingOperand => { u8(3) },
        MissingOperator => { u8(4) },
        Unbalanced => { u8(5) },
        UnknownName => { u8(6) },
        DivideByZero => { u8(7) },
        Overflow => { u8(8) },
        NoRoom => { u8(9) },
    }
}

fn trouble(fault: Fault, at: usize) -> Trouble {
    Trouble { code: fault_code(fault), at: at }
}

fn broken(fault: Fault, at: usize) -> Check {
    Check::Broken(trouble(fault, at))
}

fn open_machine(size: usize, symbol_limit: usize) -> Option<Machine> {
    match try_heap_array<Token>(size) {
        None => { Option<Machine>::None },
        Some(tokens) => {
            match try_heap_array<Step>(size) {
                None => {
                    release_heap(tokens);
                    Option<Machine>::None
                },
                Some(steps) => { open_stacks(tokens, steps, size, symbol_limit) },
            }
        },
    }
}

fn open_stacks(
    tokens: HeapArray<Token>,
    steps: HeapArray<Step>,
    size: usize,
    symbol_limit: usize
) -> Option<Machine> {
    match try_heap_array<Pending>(size) {
        None => {
            release_heap(tokens);
            release_heap(steps);
            Option<Machine>::None
        },
        Some(pending) => {
            match try_heap_array<i64>(size) {
                None => {
                    release_heap(tokens);
                    release_heap(steps);
                    release_heap(pending);
                    Option<Machine>::None
                },
                Some(stack) => {
                    match try_heap_array<Symbol>(symbol_limit) {
                        None => {
                            release_heap(tokens);
                            release_heap(steps);
                            release_heap(pending);
                            release_heap(stack);
                            Option<Machine>::None
                        },
                        Some(symbols) => {
                            Option<Machine>::Some(Machine {
                                tokens: tokens,
                                token_count: usize(0),
                                steps: steps,
                                step_count: usize(0),
                                pending: pending,
                                pending_count: usize(0),
                                stack: stack,
                                depth: usize(0),
                                symbols: symbols,
                                symbol_count: usize(0)
                            })
                        },
                    }
                },
            }
        },
    }
}

fn close_machine(machine: Machine) -> unit {
    let Machine {
        tokens, token_count, steps, step_count, pending, pending_count,
        stack, depth, symbols, symbol_count
    } = machine;
    release_heap(tokens);
    release_heap(steps);
    release_heap(pending);
    release_heap(stack);
    release_heap(symbols)
}

fn is_digit(c: u8) -> bool {
    c >= u8(48) && c <= u8(57)
}

fn is_letter(c: u8) -> bool {
    c >= u8(97) && c <= u8(122) || c >= u8(65) && c <= u8(90) || c == u8(95)
}

fn same_text(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) != len(b)) {
        return false;
    } else {
    };
    loop (i = usize(0)) {
        if (i < len(a) && i < len(b)) {
            if (read(element(a, i)) == read(element(b, i))) {
                continue(i + usize(1));
            } else {
                return false;
            }
        } else {
            return true;
        }
    }
}

fn add(a: i64, b: i64) -> Option<i64> {
    if (b >= i64(0)) {
        if (a <= i64(9223372036854775807) - b) {
            Option<i64>::Some(a + b)
        } else {
            Option<i64>::None
        }
    } else {
        if (a >= i64(-9223372036854775808) - b) {
            Option<i64>::Some(a + b)
        } else {
            Option<i64>::None
        }
    }
}

fn subtract(a: i64, b: i64) -> Option<i64> {
    if (b >= i64(0)) {
        if (a >= i64(-9223372036854775808) + b) {
            Option<i64>::Some(a - b)
        } else {
            Option<i64>::None
        }
    } else {
        if (a <= i64(9223372036854775807) + b) {
            Option<i64>::Some(a - b)
        } else {
            Option<i64>::None
        }
    }
}

fn magnitude(x: i64) -> u64 {
    if (x >= i64(0)) {
        u64(x)
    } else {
        u64(i64(0) - {x + i64(1)}) + u64(1)
    }
}

fn multiply(a: i64, b: i64) -> Option<i64> {
    let x = magnitude(a);
    let y = magnitude(b);
    if (y == u64(0)) {
        return Option<i64>::Some(i64(0));
    } else {
    };
    if (x > u64(18446744073709551615) / y) {
        return Option<i64>::None;
    } else {
    };
    let size = x * y;
    let a_negative = a < i64(0);
    let b_negative = b < i64(0);
    let negative = a_negative && !b_negative || !a_negative && b_negative;
    if (negative && size > u64(0)) {
        if (size <= u64(9223372036854775808)) {
            Option<i64>::Some(i64(0) - i64(size - u64(1)) - i64(1))
        } else {
            Option<i64>::None
        }
    } else {
        if (size <= u64(9223372036854775807)) {
            Option<i64>::Some(i64(size))
        } else {
            Option<i64>::None
        }
    }
}

fn number_end(text: span<read,u8>, start: usize) -> usize {
    loop (i = start) {
        if (i < len(text)) {
            if (is_digit(read(element(text, i)))) {
                continue(i + usize(1));
            } else {
                return i;
            }
        } else {
            return i;
        }
    }
}

fn name_end(text: span<read,u8>, start: usize) -> usize {
    loop (i = start) {
        if (i < len(text)) {
            let c = read(element(text, i));
            if (is_letter(c) || is_digit(c)) {
                continue(i + usize(1));
            } else {
                return i;
            }
        } else {
            return i;
        }
    }
}

fn number_value(digits: span<read,u8>) -> Option<i64> {
    loop (i = usize(0), value = i64(0)) {
        if (i < len(digits)) {
            let c = read(element(digits, i));
            if (c < u8(48) || c > u8(57)) {
                return Option<i64>::None;
            } else {
            };
            let shifted = match multiply(value, i64(10)) {
                None => { return Option<i64>::None; },
                Some(v) => { v },
            };
            match add(shifted, i64(c - u8(48))) {
                None => { return Option<i64>::None; },
                Some(next) => { continue(i + usize(1), next); },
            }
        } else {
            return Option<i64>::Some(value);
        }
    }
}

fn symbol_kind(c: u8) -> u8 {
    if (c == u8(43)) { return u8(3); } else { };
    if (c == u8(45)) { return u8(4); } else { };
    if (c == u8(42)) { return u8(5); } else { };
    if (c == u8(47)) { return u8(6); } else { };
    if (c == u8(40)) { return u8(7); } else { };
    if (c == u8(41)) { return u8(8); } else { };
    if (c == u8(61)) { return u8(9); } else { };
    if (c == u8(37)) { return u8(10); } else { };
    u8(0)
}

fn push_token(machine: ref<write,Machine>, token: Token) -> bool {
    let tokens = array_span(machine@tokens);
    let count = read(machine@token_count);
    if (count < len(tokens)) {
        store(element(tokens, count), token);
        store(machine@token_count, count + usize(1));
        true
    } else {
        false
    }
}

fn tokenize(machine: ref<write,Machine>, text: span<read,u8>, start: usize, end: usize) -> Check {
    store(machine@token_count, usize(0));
    loop (i = start) {
        if (i >= end || i >= len(text)) {
            return Check::Fine;
        } else {
        };
        let c = read(element(text, i));
        if (c == u8(32)) {
            continue(i + usize(1));
        } else {
        };
        let token = if (is_digit(c)) {
            let stop = number_end(text, i);
            if (stop < i || stop > len(text)) {
                return broken(Fault::BadCharacter, i);
            } else {
            };
            match number_value(subspan(text, i, stop - i)) {
                None => { return broken(Fault::NumberTooLarge, i); },
                Some(value) => { Token { kind: u8(1), start: i, count: stop - i, value: value } },
            }
        } else {
            if (is_letter(c)) {
                let stop = name_end(text, i);
                if (stop < i) {
                    return broken(Fault::BadCharacter, i);
                } else {
                };
                Token { kind: u8(2), start: i, count: stop - i, value: i64(0) }
            } else {
                let kind = symbol_kind(c);
                if (kind == u8(0)) {
                    return broken(Fault::BadCharacter, i);
                } else {
                };
                Token { kind: kind, start: i, count: usize(1), value: i64(0) }
            }
        };
        if (!push_token(machine, token)) {
            return broken(Fault::NoRoom, i);
        } else {
        };
        if (token@count > usize(0) && token@count <= len(text) - i) {
            continue(i + token@count);
        } else {
            return broken(Fault::BadCharacter, i);
        }
    }
}

fn find_symbol(machine: ref<read,Machine>, text: span<read,u8>, name: span<read,u8>) -> Option<usize> {
    let symbols = array_span(machine@symbols);
    let count = read(machine@symbol_count);
    loop (i = usize(0)) {
        if (i < count && i < len(symbols)) {
            let symbol = read(element(symbols, i));
            let start = symbol@start;
            let size = symbol@count;
            if (start <= len(text) && size <= len(text) - start) {
                if (same_text(subspan(text, start, size), name)) {
                    return Option<usize>::Some(i);
                } else {
                };
            } else {
            };
            continue(i + usize(1));
        } else {
            return Option<usize>::None;
        }
    }
}

fn symbol_slot(machine: ref<write,Machine>, text: span<read,u8>, token: Token) -> Option<usize> {
    let start = token@start;
    let size = token@count;
    if (start > len(text)) {
        return Option<usize>::None;
    } else {
    };
    if (size > len(text) - start) {
        return Option<usize>::None;
    } else {
    };
    match find_symbol(machine, text, subspan(text, start, size)) {
        Some(at) => { return Option<usize>::Some(at); },
        None => { unit },
    };
    let symbols = array_span(machine@symbols);
    let count = read(machine@symbol_count);
    if (count < len(symbols)) {
        store(element(symbols, count), Symbol { start: start, count: size, value: i64(0), known: false });
        store(machine@symbol_count, count + usize(1));
        Option<usize>::Some(count)
    } else {
        Option<usize>::None
    }
}

fn push_step(machine: ref<write,Machine>, step: Step) -> bool {
    let steps = array_span(machine@steps);
    let count = read(machine@step_count);
    if (count < len(steps)) {
        store(element(steps, count), step);
        store(machine@step_count, count + usize(1));
        true
    } else {
        false
    }
}

fn push_pending(machine: ref<write,Machine>, pending: Pending) -> bool {
    let list = array_span(machine@pending);
    let count = read(machine@pending_count);
    if (count < len(list)) {
        store(element(list, count), pending);
        store(machine@pending_count, count + usize(1));
        true
    } else {
        false
    }
}

fn top_pending(machine: ref<read,Machine>) -> Option<Pending> {
    let list = array_span(machine@pending);
    let count = read(machine@pending_count);
    if (count > usize(0) && count <= len(list)) {
        Option<Pending>::Some(read(element(list, count - usize(1))))
    } else {
        Option<Pending>::None
    }
}

fn drop_pending(machine: ref<write,Machine>) -> unit {
    let count = read(machine@pending_count);
    if (count > usize(0)) {
        store(machine@pending_count, count - usize(1));
    } else {
    };
}

fn strength(kind: u8) -> u8 {
    if (kind == u8(3) || kind == u8(4)) {
        u8(1)
    } else {
        if (kind == u8(5) || kind == u8(6) || kind == u8(10)) {
            u8(2)
        } else {
            if (kind == u8(11)) { u8(3) } else { u8(0) }
        }
    }
}

fn emit_operator(machine: ref<write,Machine>, pending: Pending) -> bool {
    push_step(machine, Step { code: pending@kind, value: i64(0), slot: usize(0), at: pending@at })
}

fn unwind(machine: ref<write,Machine>, least: u8) -> bool {
    loop () {
        match top_pending(machine) {
            None => { return true; },
            Some(top) => {
                let power = strength(top@kind);
                if (power == u8(0) || power < least) {
                    return true;
                } else {
                };
                drop_pending(machine);
                if (emit_operator(machine, top)) {
                    continue();
                } else {
                    return false;
                }
            },
        }
    }
}

fn close_group(machine: ref<write,Machine>, at: usize) -> Check {
    if (!unwind(machine, u8(1))) {
        return broken(Fault::NoRoom, at);
    } else {
    };
    match top_pending(machine) {
        None => { broken(Fault::Unbalanced, at) },
        Some(_) => {
            drop_pending(machine);
            Check::Fine
        },
    }
}

fn operand(machine: ref<write,Machine>, text: span<read,u8>, token: Token) -> Check {
    if (token@kind == u8(1)) {
        let step = Step { code: u8(1), value: token@value, slot: usize(0), at: token@start };
        return if (push_step(machine, step)) { Check::Fine } else { broken(Fault::NoRoom, token@start) };
    } else {
    };
    match symbol_slot(machine, text, token) {
        None => { broken(Fault::NoRoom, token@start) },
        Some(slot) => {
            let step = Step { code: u8(2), value: i64(0), slot: slot, at: token@start };
            if (push_step(machine, step)) { Check::Fine } else { broken(Fault::NoRoom, token@start) }
        },
    }
}

fn translate(machine: ref<write,Machine>, text: span<read,u8>, first: usize, end: usize) -> Check {
    let tokens = array_span(machine@tokens);
    let count = read(machine@token_count);
    store(machine@step_count, usize(0));
    store(machine@pending_count, usize(0));
    let ready = loop (i = first, need_operand = true) {
        if (i >= count || i >= len(tokens)) {
            break !need_operand;
        } else {
        };
        let token = read(element(tokens, i));
        let kind = token@kind;
        let at = token@start;
        if (kind == u8(1) || kind == u8(2)) {
            if (!need_operand) {
                return broken(Fault::MissingOperator, at);
            } else {
            };
            match operand(machine, text, token) {
                Fine => { continue(i + usize(1), false); },
                Broken(t) => { return Check::Broken(t); },
            }
        } else {
        };
        if (kind == u8(7)) {
            if (!need_operand) {
                return broken(Fault::MissingOperator, at);
            } else {
            };
            if (push_pending(machine, Pending { kind: kind, at: at })) {
                continue(i + usize(1), true);
            } else {
                return broken(Fault::NoRoom, at);
            }
        } else {
        };
        if (need_operand && kind == u8(4)) {
            if (push_pending(machine, Pending { kind: u8(11), at: at })) {
                continue(i + usize(1), true);
            } else {
                return broken(Fault::NoRoom, at);
            }
        } else {
        };
        if (need_operand || kind == u8(9)) {
            return broken(Fault::MissingOperand, at);
        } else {
        };
        if (kind == u8(8)) {
            match close_group(machine, at) {
                Fine => { continue(i + usize(1), false); },
                Broken(t) => { return Check::Broken(t); },
            }
        } else {
        };
        if (unwind(machine, strength(kind)) && push_pending(machine, Pending { kind: kind, at: at })) {
            continue(i + usize(1), true);
        } else {
            return broken(Fault::NoRoom, at);
        }
    };
    if (!ready) {
        return broken(Fault::MissingOperand, end);
    } else {
    };
    if (!unwind(machine, u8(1))) {
        return broken(Fault::NoRoom, end);
    } else {
    };
    match top_pending(machine) {
        None => { Check::Fine },
        Some(left) => { broken(Fault::Unbalanced, left@at) },
    }
}

fn push_value(machine: ref<write,Machine>, value: i64) -> bool {
    let stack = array_span(machine@stack);
    let depth = read(machine@depth);
    if (depth < len(stack)) {
        store(element(stack, depth), value);
        store(machine@depth, depth + usize(1));
        true
    } else {
        false
    }
}

fn pop_value(machine: ref<write,Machine>) -> Option<i64> {
    let stack = array_span(machine@stack);
    let depth = read(machine@depth);
    if (depth > usize(0) && depth <= len(stack)) {
        let below = depth - usize(1);
        store(machine@depth, below);
        Option<i64>::Some(read(element(stack, below)))
    } else {
        Option<i64>::None
    }
}

fn compute(code: u8, a: i64, b: i64) -> Result<i64,Fault> {
    let result = if (code == u8(3)) {
        add(a, b)
    } else {
        if (code == u8(4)) {
            subtract(a, b)
        } else {
            if (code == u8(5)) {
                multiply(a, b)
            } else {
                if (code == u8(10)) {
                    Option<i64>::Some(a % b)
                } else {
                    if (b == i64(0)) {
                        return Result<i64,Fault>::Err(Fault::DivideByZero);
                    } else {
                    };
                    if (a == i64(-9223372036854775808) && b == i64(-1)) {
                        Option<i64>::None
                    } else {
                        Option<i64>::Some(a / b)
                    }
                }
            }
        }
    };
    match result {
        None => { Result<i64,Fault>::Err(Fault::Overflow) },
        Some(value) => { Result<i64,Fault>::Ok(value) },
    }
}

fn load_symbol(machine: ref<read,Machine>, slot: usize) -> Option<i64> {
    let symbols = array_span(machine@symbols);
    if (slot < len(symbols)) {
        let symbol = read(element(symbols, slot));
        if (symbol@known) { Option<i64>::Some(symbol@value) } else { Option<i64>::None }
    } else {
        Option<i64>::None
    }
}

fn operate(machine: ref<write,Machine>, code: u8) -> Result<i64,Fault> {
    let right = match pop_value(machine) {
        None => { return Result<i64,Fault>::Err(Fault::MissingOperand); },
        Some(v) => { v },
    };
    if (code == u8(11)) {
        return match subtract(i64(0), right) {
            None => { Result<i64,Fault>::Err(Fault::Overflow) },
            Some(v) => { Result<i64,Fault>::Ok(v) },
        };
    } else {
    };
    match pop_value(machine) {
        None => { Result<i64,Fault>::Err(Fault::MissingOperand) },
        Some(left) => { compute(code, left, right) },
    }
}

fn execute(machine: ref<write,Machine>) -> Evaluated {
    let steps = array_span(machine@steps);
    let count = read(machine@step_count);
    store(machine@depth, usize(0));
    loop (i = usize(0)) {
        if (i >= count || i >= len(steps)) {
            return match pop_value(machine) {
                None => { Evaluated::Stopped(trouble(Fault::MissingOperand, usize(0))) },
                Some(value) => { Evaluated::Number(value) },
            };
        } else {
        };
        let step = read(element(steps, i));
        let value = if (step@code == u8(1)) {
            step@value
        } else {
            if (step@code == u8(2)) {
                match load_symbol(machine, step@slot) {
                    None => { return Evaluated::Stopped(trouble(Fault::UnknownName, step@at)); },
                    Some(v) => { v },
                }
            } else {
                match operate(machine, step@code) {
                    Err(fault) => { return Evaluated::Stopped(trouble(fault, step@at)); },
                    Ok(v) => { v },
                }
            }
        };
        if (push_value(machine, value)) {
            continue(i + usize(1));
        } else {
            return Evaluated::Stopped(trouble(Fault::NoRoom, step@at));
        }
    }
}

fn assignment_target(machine: ref<read,Machine>) -> Option<Token> {
    let tokens = array_span(machine@tokens);
    let count = read(machine@token_count);
    if (count >= usize(2) && len(tokens) >= usize(2)) {
        let name = read(element(tokens, usize(0)));
        let equals = read(element(tokens, usize(1)));
        if (name@kind == u8(2) && equals@kind == u8(9)) {
            Option<Token>::Some(name)
        } else {
            Option<Token>::None
        }
    } else {
        Option<Token>::None
    }
}

fn assign(machine: ref<write,Machine>, text: span<read,u8>, target: Token, value: i64) -> bool {
    match symbol_slot(machine, text, target) {
        None => { false },
        Some(slot) => {
            let symbols = array_span(machine@symbols);
            if (slot < len(symbols)) {
                let symbol = element(symbols, slot);
                store(symbol@value, value);
                store(symbol@known, true);
                true
            } else {
                false
            }
        },
    }
}

fn run_line(machine: ref<write,Machine>, text: span<read,u8>, start: usize, end: usize) -> Evaluated {
    match tokenize(machine, text, start, end) {
        Fine => { unit },
        Broken(t) => { return Evaluated::Stopped(t); },
    };
    let target = assignment_target(machine);
    let first = match target {
        None => { usize(0) },
        Some(_) => { usize(2) },
    };
    match translate(machine, text, first, end) {
        Fine => { unit },
        Broken(t) => { return Evaluated::Stopped(t); },
    };
    let result = execute(machine);
    match result {
        Stopped(_) => { result },
        Number(value) => {
            match target {
                None => { result },
                Some(name) => {
                    if (assign(machine, text, name, value)) {
                        result
                    } else {
                        Evaluated::Stopped(trouble(Fault::NoRoom, name@start))
                    }
                },
            }
        },
    }
}

fn answer_of(result: Evaluated, start: usize) -> Answer {
    match result {
        Number(value) => { Answer { good: true, value: value, code: u8(0), at: usize(0) } },
        Stopped(t) => {
            let column = if (t@at >= start) { t@at - start } else { usize(0) };
            Answer { good: false, value: i64(0), code: t@code, at: column }
        },
    }
}

fn run_script(machine: ref<write,Machine>, text: span<read,u8>, answers: span<write,Answer>) -> usize {
    loop (start = usize(0), done = usize(0)) {
        if (start >= len(text) || done >= len(answers)) {
            return done;
        } else {
        };
        let end = loop (i = start) {
            if (i < len(text)) {
                if (read(element(text, i)) == u8(10)) {
                    break i;
                } else {
                    continue(i + usize(1));
                }
            } else {
                break i;
            }
        };
        store(element(answers, done), answer_of(run_line(machine, text, start, end), start));
        if (end < len(text)) {
            continue(end + usize(1), done + usize(1));
        } else {
            return done + usize(1);
        }
    }
}

fn script_text() -> Array<u8,326> {
    Array<u8,326>{
        u8(97), u8(32), u8(61), u8(32), u8(54), u8(10), u8(98), u8(32), u8(61), u8(32), u8(55), u8(10),
        u8(97), u8(32), u8(42), u8(32), u8(98), u8(10), u8(40), u8(97), u8(32), u8(43), u8(32), u8(98),
        u8(41), u8(32), u8(42), u8(32), u8(50), u8(32), u8(45), u8(32), u8(49), u8(48), u8(32), u8(47),
        u8(32), u8(51), u8(10), u8(99), u8(117), u8(98), u8(101), u8(32), u8(61), u8(32), u8(97), u8(32),
        u8(42), u8(32), u8(97), u8(32), u8(42), u8(32), u8(97), u8(10), u8(99), u8(117), u8(98), u8(101),
        u8(32), u8(47), u8(32), u8(40), u8(98), u8(32), u8(45), u8(32), u8(55), u8(41), u8(10), u8(99),
        u8(117), u8(98), u8(101), u8(32), u8(45), u8(32), u8(49), u8(54), u8(32), u8(45), u8(32), u8(49),
        u8(48), u8(48), u8(10), u8(57), u8(50), u8(50), u8(51), u8(51), u8(55), u8(50), u8(48), u8(51),
        u8(54), u8(56), u8(53), u8(52), u8(55), u8(55), u8(53), u8(56), u8(48), u8(55), u8(32), u8(43),
        u8(32), u8(49), u8(10), u8(50), u8(32), u8(42), u8(32), u8(40), u8(51), u8(32), u8(43), u8(32),
        u8(52), u8(10), u8(100), u8(32), u8(43), u8(32), u8(49), u8(10), u8(51), u8(32), u8(36), u8(32),
        u8(52), u8(10), u8(56), u8(32), u8(56), u8(10), u8(53), u8(32), u8(45), u8(10), u8(52), u8(32),
        u8(43), u8(32), u8(53), u8(41), u8(10), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57),
        u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57), u8(57),
        u8(57), u8(10), u8(98), u8(32), u8(61), u8(32), u8(98), u8(32), u8(45), u8(32), u8(49), u8(48),
        u8(10), u8(98), u8(32), u8(42), u8(32), u8(53), u8(32), u8(47), u8(32), u8(50), u8(10), u8(40),
        u8(48), u8(32), u8(45), u8(32), u8(57), u8(50), u8(50), u8(51), u8(51), u8(55), u8(50), u8(48),
        u8(51), u8(54), u8(56), u8(53), u8(52), u8(55), u8(55), u8(53), u8(56), u8(48), u8(55), u8(32),
        u8(45), u8(32), u8(49), u8(41), u8(32), u8(47), u8(32), u8(40), u8(98), u8(32), u8(43), u8(32),
        u8(50), u8(41), u8(10), u8(45), u8(97), u8(32), u8(43), u8(32), u8(50), u8(32), u8(42), u8(32),
        u8(45), u8(51), u8(10), u8(50), u8(32), u8(45), u8(32), u8(45), u8(98), u8(10), u8(49), u8(55),
        u8(32), u8(37), u8(32), u8(53), u8(32), u8(42), u8(32), u8(50), u8(10), u8(45), u8(49), u8(55),
        u8(32), u8(37), u8(32), u8(53), u8(10), u8(45), u8(32), u8(40), u8(97), u8(32), u8(37), u8(32),
        u8(52), u8(41), u8(32), u8(42), u8(32), u8(51), u8(10), u8(97), u8(32), u8(37), u8(32), u8(40),
        u8(98), u8(32), u8(43), u8(32), u8(51), u8(41), u8(10), u8(45), u8(40), u8(45), u8(57), u8(50),
        u8(50), u8(51), u8(51), u8(55), u8(50), u8(48), u8(51), u8(54), u8(56), u8(53), u8(52), u8(55),
        u8(55), u8(53), u8(56), u8(48), u8(55), u8(32), u8(45), u8(32), u8(49), u8(41), u8(10), u8(42),
        u8(32), u8(51)
    }
}

fn number_answer(v: i64) -> Answer {
    Answer { good: true, value: v, code: u8(0), at: usize(0) }
}

fn failure(code: u8, at: usize) -> Answer {
    Answer { good: false, value: i64(0), code: code, at: at }
}

fn expected_answers() -> Array<Answer,26> {
    Array<Answer,26>{
        number_answer(i64(6)),
        number_answer(i64(7)),
        number_answer(i64(42)),
        number_answer(i64(23)),
        number_answer(i64(216)),
        failure(u8(7), usize(5)),
        number_answer(i64(100)),
        failure(u8(8), usize(20)),
        failure(u8(5), usize(4)),
        failure(u8(6), usize(0)),
        failure(u8(1), usize(2)),
        failure(u8(4), usize(2)),
        failure(u8(3), usize(3)),
        failure(u8(5), usize(5)),
        failure(u8(2), usize(0)),
        number_answer(i64(-3)),
        number_answer(i64(-7)),
        failure(u8(8), usize(30)),
        number_answer(i64(-12)),
        number_answer(i64(-1)),
        number_answer(i64(4)),
        number_answer(i64(-2)),
        number_answer(i64(-6)),
        failure(u8(7), usize(2)),
        failure(u8(8), usize(0)),
        failure(u8(3), usize(0))
    }
}

fn compare(answers: span<read,Answer>, wanted: span<read,Answer>) -> unit {
    loop (i = usize(0)) {
        if (i < len(answers) && i < len(wanted)) {
            let got = read(element(answers, i));
            let want = read(element(wanted, i));
            assert(got@value == want@value);
            assert(got@code == want@code);
            assert(got@at == want@at);
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
}

fn check_multiply() -> unit {
    let smallest = match multiply(i64(-4294967296), i64(2147483648)) {
        None => { i64(0) },
        Some(v) => { v },
    };
    assert(smallest == i64(-9223372036854775808));
    let too_large = match multiply(i64(4294967296), i64(2147483648)) {
        None => { true },
        Some(_) => { false },
    };
    assert(too_large);
    let positive = match multiply(i64(-12), i64(-12)) {
        None => { i64(0) },
        Some(v) => { v },
    };
    assert(positive == i64(144));
}

fn run_all(machine: ref<write,Machine>) -> unit {
    let text = script_text();
    let wanted = expected_answers();
    match try_heap_array<Answer>(usize(32)) {
        None => { unit },
        Some(answers) => {
            let done = loan_write(answers) { |a|
                loan_read(text) { |t| run_script(machine, array_span(t), array_span(a)) }
            };
            assert(done == usize(26));
            loan_read(answers) { |a|
                loan_read(wanted) { |w| compare(array_span(a), array_span(w)) }
            };
            release_heap(answers)
        },
    }
}

fn main() -> unit {
    check_multiply();
    match open_machine(usize(64), usize(16)) {
        None => { unit },
        Some(machine) => {
            loan_write(machine) { |w| run_all(w) };
            let symbols = machine@symbol_count;
            assert(symbols == usize(4));
            close_machine(machine)
        },
    }
}
