struct Token { kind: u8, start: usize, size: usize, value: i64 }
struct Node { kind: u8, left: usize, right: usize, value: i64 }
struct Instr { op: u8, slot: usize, value: i64 }
struct Cursor { at: usize, failed: bool, fail_at: usize }
struct Program { nodes: HeapArray<Node>, node_count: usize, code: HeapArray<Instr>, code_count: usize, folded: usize }
sum RunError { StackEmpty, StackFull, DivideByZero, Overflow, BadCode, }
sum Outcome { Value(i64), SyntaxError(usize), Failed(RunError), NoMemory, }

fn kind_end() -> u8 { u8(0) }
fn kind_number() -> u8 { u8(1) }
fn kind_name() -> u8 { u8(2) }

fn is_digit(c: u8) -> bool {
    c >= u8(48) && c <= u8(57)
}

fn is_lower(c: u8) -> bool {
    c >= u8(97) && c <= u8(122)
}

fn is_symbol(c: u8) -> bool {
    c == u8(43) || c == u8(45) || c == u8(42) || c == u8(47)
        || c == u8(40) || c == u8(41) || c == u8(61) || c == u8(59)
}

fn plain_token(kind: u8, start: usize) -> Token {
    Token { kind: kind, start: start, size: usize(1), value: i64(0) }
}

fn read_number(text: span<read,u8>, start: usize) -> Option<Token> {
    loop (i = start, value = i64(0), size = usize(0)) {
        if (i < len(text)) {
            let c = read(element(text, i));
            if (is_digit(c)) {
                if (value < i64(0) || value > i64(100000000000000)) { break Option<Token>::None; } else { };
                if (c < u8(48) || size >= usize(18)) { break Option<Token>::None; } else { };
                continue(i + usize(1), value * i64(10) + i64(c - u8(48)), size + usize(1));
            } else {
                break Option<Token>::Some(Token { kind: kind_number(), start: start, size: size, value: value });
            }
        } else {
            break Option<Token>::Some(Token { kind: kind_number(), start: start, size: size, value: value });
        }
    }
}

fn next_token(text: span<read,u8>, from: usize) -> Option<Token> {
    let start = loop (i = from) {
        if (i < len(text)) {
            let c = read(element(text, i));
            if (c == u8(32) || c == u8(10)) { continue(i + usize(1)); } else { break i; }
        } else { break i; }
    };
    if (start >= len(text)) {
        return Option<Token>::Some(Token { kind: kind_end(), start: start, size: usize(0), value: i64(0) });
    } else { };
    let c = read(element(text, start));
    if (is_digit(c)) { return read_number(text, start); } else { };
    if (c >= u8(97) && c <= u8(122)) {
        return Option<Token>::Some(Token { kind: kind_name(), start: start, size: usize(1), value: i64(c - u8(97)) });
    } else { };
    if (is_symbol(c)) {
        Option<Token>::Some(plain_token(c, start))
    } else {
        Option<Token>::None
    }
}

fn tokenize(text: span<read,u8>, tokens: span<write,Token>) -> Result<usize,usize> {
    loop (at = usize(0), count = usize(0)) {
        if (count >= len(tokens)) { break Result<usize,usize>::Err(at); } else { };
        match next_token(text, at) {
            None => { break Result<usize,usize>::Err(at); },
            Some(token) => {
                store(element(tokens, count), token);
                if (token@kind == kind_end()) { break Result<usize,usize>::Ok(count + usize(1)); } else { };
                if (token@start >= len(text) || token@size > len(text) - token@start) {
                    break Result<usize,usize>::Err(at);
                } else { };
                continue(token@start + token@size, count + usize(1));
            },
        }
    }
}

fn peek(tokens: span<read,Token>, c: ref<read,Cursor>) -> Token {
    let at = read(c@at);
    if (at < len(tokens)) { read(element(tokens, at)) } else { plain_token(kind_end(), at) }
}

fn advance(tokens: span<read,Token>, c: ref<write,Cursor>) -> unit {
    let at = read(c@at);
    if (at < len(tokens)) { store(c@at, at + usize(1)); } else { };
}

fn fail(tokens: span<read,Token>, c: ref<write,Cursor>) -> usize {
    if (!read(c@failed)) {
        let token = peek(tokens, c);
        store(c@failed, true);
        store(c@fail_at, token@start);
    } else { };
    usize(0)
}

fn new_node(nodes: span<write,Node>, count: ref<write,usize>, node: Node) -> usize {
    let at = read(count);
    if (at < len(nodes)) {
        store(element(nodes, at), node);
        store(count, at + usize(1));
        at
    } else { usize(0) }
}

fn number_node(value: i64) -> Node {
    Node { kind: kind_number(), left: usize(0), right: usize(0), value: value }
}

fn parse_primary(tokens: span<read,Token>, c: ref<write,Cursor>, nodes: span<write,Node>, count: ref<write,usize>, depth: u32) -> usize {
    let token = peek(tokens, c);
    if (depth == u32(0)) { return fail(tokens, c); } else { };
    if (token@kind == kind_number()) {
        advance(tokens, c);
        return new_node(nodes, count, number_node(token@value));
    } else { };
    if (token@kind == kind_name()) {
        advance(tokens, c);
        return new_node(nodes, count, Node { kind: kind_name(), left: usize(0), right: usize(0), value: token@value });
    } else { };
    if (token@kind == u8(45)) {
        advance(tokens, c);
        let zero = new_node(nodes, count, number_node(i64(0)));
        let operand = parse_primary(tokens, c, nodes, count, depth - u32(1));
        return new_node(nodes, count, Node { kind: u8(45), left: zero, right: operand, value: i64(0) });
    } else { };
    if (token@kind == u8(40)) {
        advance(tokens, c);
        let inner = parse_sum(tokens, c, nodes, count, depth - u32(1));
        let close = peek(tokens, c);
        if (close@kind == u8(41)) { advance(tokens, c); inner } else { fail(tokens, c) }
    } else { fail(tokens, c) }
}

fn parse_product(tokens: span<read,Token>, c: ref<write,Cursor>, nodes: span<write,Node>, count: ref<write,usize>, depth: u32) -> usize {
    if (depth == u32(0)) { return fail(tokens, c); } else { };
    let first = parse_primary(tokens, c, nodes, count, depth - u32(1));
    loop (left = first) {
        let token = peek(tokens, c);
        if ({ token@kind == u8(42) || token@kind == u8(47) } && !read_flag(c)) {
            advance(tokens, c);
            let right = parse_primary(tokens, c, nodes, count, depth - u32(1));
            continue(new_node(nodes, count, Node { kind: token@kind, left: left, right: right, value: i64(0) }));
        } else { break left; }
    }
}

fn parse_sum(tokens: span<read,Token>, c: ref<write,Cursor>, nodes: span<write,Node>, count: ref<write,usize>, depth: u32) -> usize {
    if (depth == u32(0)) { return fail(tokens, c); } else { };
    let first = parse_product(tokens, c, nodes, count, depth - u32(1));
    loop (left = first) {
        let token = peek(tokens, c);
        if ({ token@kind == u8(43) || token@kind == u8(45) } && !read_flag(c)) {
            advance(tokens, c);
            let right = parse_product(tokens, c, nodes, count, depth - u32(1));
            continue(new_node(nodes, count, Node { kind: token@kind, left: left, right: right, value: i64(0) }));
        } else { break left; }
    }
}

fn read_flag(c: ref<read,Cursor>) -> bool {
    read(c@failed)
}

fn calculate(op: u8, a: i64, b: i64) -> Result<i64,RunError> {
    if (a < i64(-3000000000) || a > i64(3000000000) || b < i64(-3000000000) || b > i64(3000000000)) {
        return Result<i64,RunError>::Err(RunError::Overflow);
    } else { };
    if (op == u8(43)) { return Result<i64,RunError>::Ok(a + b); } else { };
    if (op == u8(45)) { return Result<i64,RunError>::Ok(a - b); } else { };
    if (op == u8(42)) { return Result<i64,RunError>::Ok(a * b); } else { };
    if (op == u8(47)) {
        if (b == i64(0)) { Result<i64,RunError>::Err(RunError::DivideByZero) } else { Result<i64,RunError>::Ok(a / b) }
    } else { Result<i64,RunError>::Err(RunError::BadCode) }
}

fn is_operator(kind: u8) -> bool {
    kind == u8(43) || kind == u8(45) || kind == u8(42) || kind == u8(47)
}

fn node_at(nodes: span<read,Node>, at: usize) -> Node {
    if (at < len(nodes)) { read(element(nodes, at)) } else { number_node(i64(0)) }
}

fn fold(nodes: span<write,Node>, at: usize, folded: ref<write,usize>, depth: u32) -> unit {
    if (at >= len(nodes) || depth == u32(0)) { return unit; } else { };
    let node = read(element(nodes, at));
    if (!is_operator(node@kind)) { return unit; } else { };
    fold(nodes, node@left, folded, depth - u32(1));
    fold(nodes, node@right, folded, depth - u32(1));
    let left = node_at(nodes, node@left);
    let right = node_at(nodes, node@right);
    if (left@kind == kind_number() && right@kind == kind_number()) {
        match calculate(node@kind, left@value, right@value) {
            Err(e) => { unit },
            Ok(value) => {
                store(element(nodes, at), number_node(value));
                let so_far = read(folded);
                assert(so_far < usize(1000000));
                store(folded, so_far + usize(1));
            },
        }
    } else { }
}

fn emit(code: span<write,Instr>, count: ref<write,usize>, instr: Instr) -> bool {
    let at = read(count);
    if (at < len(code)) {
        store(element(code, at), instr);
        store(count, at + usize(1));
        true
    } else { false }
}

fn compile(nodes: span<read,Node>, at: usize, code: span<write,Instr>, count: ref<write,usize>, depth: u32) -> bool {
    if (at >= len(nodes) || depth == u32(0)) { return false; } else { };
    let node = read(element(nodes, at));
    if (node@kind == kind_number()) {
        return emit(code, count, Instr { op: kind_number(), slot: usize(0), value: node@value });
    } else { };
    if (node@kind == kind_name()) {
        if (node@value < i64(0) || node@value > i64(25)) { return false; } else { };
        return emit(code, count, Instr { op: kind_name(), slot: usize(node@value), value: i64(0) });
    } else { };
    let left_ok = compile(nodes, node@left, code, count, depth - u32(1));
    let right_ok = compile(nodes, node@right, code, count, depth - u32(1));
    left_ok && right_ok && emit(code, count, Instr { op: node@kind, slot: usize(0), value: i64(0) })
}

fn compile_statement(tokens: span<read,Token>, c: ref<write,Cursor>, p: ref<write,Program>) -> bool {
    store(p@node_count, usize(0));
    let nodes = array_span(p@nodes);
    let code = array_span(p@code);
    let first = peek(tokens, c);
    let start = read(c@at);
    let assigns = if (first@kind == kind_name() && start < len(tokens)) {
        let after = start + usize(1);
        if (after < len(tokens)) {
            let second = read(element(tokens, after));
            second@kind == u8(61)
        } else { false }
    } else { false };
    if (assigns) { advance(tokens, c); advance(tokens, c); } else { };
    let root = parse_sum(tokens, c, nodes, p@node_count, u32(40));
    if (read_flag(c)) { return false; } else { };
    fold(nodes, root, p@folded, u32(60));
    let compiled = compile(nodes, root, code, p@code_count, u32(60));
    if (!compiled) { return false; } else { };
    if (!assigns) { return emit(code, p@code_count, Instr { op: u8(59), slot: usize(26), value: i64(0) }); } else { };
    if (first@value < i64(0) || first@value > i64(25)) { return false; } else { };
    emit(code, p@code_count, Instr { op: u8(61), slot: usize(first@value), value: i64(0) })
}

fn compile_all(tokens: span<read,Token>, c: ref<write,Cursor>, p: ref<write,Program>) -> bool {
    loop () {
        let token = peek(tokens, c);
        if (token@kind == kind_end()) { break true; } else { };
        if (!compile_statement(tokens, c, p)) {
            let ignored = fail(tokens, c);
            break false;
        } else { };
        let end = peek(tokens, c);
        if (end@kind == u8(59)) {
            advance(tokens, c);
            continue();
        } else {
            if (end@kind == kind_end()) { break true; } else {
                let ignored = fail(tokens, c);
                break false;
            }
        }
    }
}

fn push(stack: span<write,i64>, depth: ref<write,usize>, value: i64) -> bool {
    let at = read(depth);
    if (at < len(stack)) {
        store(element(stack, at), value);
        store(depth, at + usize(1));
        true
    } else { false }
}

fn pop(stack: span<read,i64>, depth: ref<write,usize>) -> Option<i64> {
    let count = read(depth);
    if (count > usize(0) && count <= len(stack)) {
        let top = count - usize(1);
        store(depth, top);
        Option<i64>::Some(read(element(stack, top)))
    } else { Option<i64>::None }
}

fn run_binary(op: u8, stack: span<write,i64>, depth: ref<write,usize>) -> Result<i64,RunError> {
    let b = match pop(stack, depth) {
        None => { return Result<i64,RunError>::Err(RunError::StackEmpty); },
        Some(v) => { v },
    };
    let a = match pop(stack, depth) {
        None => { return Result<i64,RunError>::Err(RunError::StackEmpty); },
        Some(v) => { v },
    };
    match calculate(op, a, b) {
        Err(e) => { Result<i64,RunError>::Err(e) },
        Ok(v) => {
            if (push(stack, depth, v)) {
                Result<i64,RunError>::Ok(v)
            } else {
                Result<i64,RunError>::Err(RunError::StackFull)
            }
        },
    }
}

fn run_store(slot: usize, stack: span<read,i64>, depth: ref<write,usize>, slots: span<write,i64>) -> Result<i64,RunError> {
    match pop(stack, depth) {
        None => { Result<i64,RunError>::Err(RunError::StackEmpty) },
        Some(v) => {
            if (slot < len(slots)) {
                store(element(slots, slot), v);
                Result<i64,RunError>::Ok(v)
            } else { Result<i64,RunError>::Err(RunError::BadCode) }
        },
    }
}

fn run_push(value: i64, stack: span<write,i64>, depth: ref<write,usize>) -> Result<i64,RunError> {
    if (push(stack, depth, value)) {
        Result<i64,RunError>::Ok(value)
    } else {
        Result<i64,RunError>::Err(RunError::StackFull)
    }
}

fn execute(code: span<read,Instr>, stack: span<write,i64>, slots: span<write,i64>) -> Result<i64,RunError> {
    let depth = usize(0);
    loan_write(depth) { |d|
        loop (pc = usize(0), last = i64(0)) {
            if (pc < len(code)) {
                let instr = read(element(code, pc));
                let step = if (instr@op == kind_number()) { run_push(instr@value, stack, d) } else {
                    if (instr@op == kind_name()) {
                        if (instr@slot < len(slots)) {
                            run_push(read(element(slots, instr@slot)), stack, d)
                        } else { Result<i64,RunError>::Err(RunError::BadCode) }
                    } else {
                        if (instr@op == u8(61) || instr@op == u8(59)) {
                            run_store(instr@slot, stack, d, slots)
                        } else { run_binary(instr@op, stack, d) }
                    }
                };
                match step {
                    Err(e) => { break Result<i64,RunError>::Err(e); },
                    Ok(v) => { continue(pc + usize(1), v); },
                }
            } else { break Result<i64,RunError>::Ok(last); }
        }
    }
}

fn new_program(size: usize) -> Option<Program> {
    match try_heap_array<Node>(size) {
        None => { Option<Program>::None },
        Some(nodes) => {
            match try_heap_array<Instr>(size) {
                None => { release_heap(nodes); Option<Program>::None },
                Some(code) => {
                    Option<Program>::Some(Program { nodes: nodes, node_count: usize(0), code: code, code_count: usize(0), folded: usize(0) })
                },
            }
        },
    }
}

fn end_program(p: Program) -> unit {
    let Program { nodes, node_count, code, code_count, folded } = p;
    release_heap(nodes);
    release_heap(code);
}

fn run_program(p: ref<read,Program>, slots: span<write,i64>) -> Outcome {
    match try_heap_array<i64>(usize(32)) {
        None => { Outcome::NoMemory },
        Some(stack) => {
            let code = array_span(p@code);
            let count = read(p@code_count);
            let result = if (count <= len(code)) {
                loan_write(stack) { |s| execute(subspan(code, usize(0), count), array_span(s), slots) }
            } else { Result<i64,RunError>::Err(RunError::BadCode) };
            release_heap(stack);
            match result {
                Ok(v) => { Outcome::Value(v) },
                Err(e) => { Outcome::Failed(e) },
            }
        },
    }
}

fn evaluate_tokens(tokens: span<read,Token>, slots: span<write,i64>, folded: ref<write,usize>) -> Outcome {
    match new_program(usize(128)) {
        None => { Outcome::NoMemory },
        Some(p) => {
            let cursor = Cursor { at: usize(0), failed: false, fail_at: usize(0) };
            let compiled = loan_write(p) { |w|
                loan_write(cursor) { |c| compile_all(tokens, c, w) }
            };
            let outcome = if (compiled) {
                loan_read(p) { |r| run_program(r, slots) }
            } else { Outcome::SyntaxError(cursor@fail_at) };
            store(folded, p@folded);
            end_program(p);
            outcome
        },
    }
}

fn evaluate(text: span<read,u8>, slots: span<write,i64>, folded: ref<write,usize>) -> Outcome {
    if (len(text) > usize(1000)) { return Outcome::NoMemory; } else { };
    match try_heap_array<Token>(len(text) + usize(1)) {
        None => { Outcome::NoMemory },
        Some(tokens) => {
            let outcome = loan_write(tokens) { |w|
                let all = array_span(w);
                match tokenize(text, all) {
                    Err(at) => { Outcome::SyntaxError(at) },
                    Ok(count) => {
                        if (count <= len(all)) {
                            evaluate_tokens(subspan(all, usize(0), count), slots, folded)
                        } else { Outcome::NoMemory }
                    },
                }
            };
            release_heap(tokens);
            outcome
        },
    }
}

fn outcome_code(o: Outcome) -> i64 {
    match o {
        Value(v) => { v },
        SyntaxError(at) => { if (at < usize(1000)) { i64(-1000) - i64(at) } else { i64(-1) } },
        NoMemory => { i64(-2) },
        Failed(e) => {
            match e {
                StackEmpty => { i64(-3) },
                StackFull => { i64(-4) },
                DivideByZero => { i64(-5) },
                Overflow => { i64(-6) },
                BadCode => { i64(-7) },
            }
        },
    }
}

fn answer(text: span<read,u8>, folded: ref<write,usize>) -> i64 {
    match try_heap_array<i64>(usize(27)) {
        None => { i64(-2) },
        Some(slots) => {
            let outcome = loan_write(slots) { |s| evaluate(text, array_span(s), folded) };
            release_heap(slots);
            outcome_code(outcome)
        },
    }
}

fn main() -> unit {
    let folded = usize(0);
    let simple = Array<u8,15>{
        u8(50), u8(32), u8(43), u8(32), u8(51), u8(32), u8(42), u8(32), u8(40), u8(55), u8(32), u8(45), u8(32), u8(52), u8(41)
    };
    let a = loan_write(folded) { |f| loan_read(simple) { |r| answer(array_span(r), f) } };
    assert(a == i64(11));
    assert(folded == usize(3));
    let program = Array<u8,44>{
        u8(97), u8(32), u8(61), u8(32), u8(49), u8(50), u8(59), u8(32), u8(98), u8(32), u8(61), u8(32), u8(97), u8(32), u8(42), u8(32),
        u8(97), u8(32), u8(45), u8(32), u8(52), u8(59), u8(10), u8(99), u8(32), u8(61), u8(32), u8(45), u8(98), u8(32), u8(47), u8(32),
        u8(55), u8(59), u8(32), u8(99), u8(32), u8(43), u8(32), u8(97), u8(32), u8(42), u8(32), u8(50)
    };
    let b = loan_write(folded) { |f| loan_read(program) { |r| answer(array_span(r), f) } };
    assert(b == i64(4));
    assert(folded == usize(0));
    let zero = Array<u8,19>{
        u8(120), u8(32), u8(61), u8(32), u8(53), u8(59), u8(32), u8(49), u8(48), u8(32), u8(47), u8(32), u8(40), u8(120), u8(32), u8(45),
        u8(32), u8(53), u8(41)
    };
    let c = loan_write(folded) { |f| loan_read(zero) { |r| answer(array_span(r), f) } };
    assert(c == i64(-5));
    let open = Array<u8,6>{u8(40), u8(49), u8(32), u8(43), u8(32), u8(50)};
    let d = loan_write(folded) { |f| loan_read(open) { |r| answer(array_span(r), f) } };
    assert(d == i64(-1006));
    let strange = Array<u8,5>{u8(49), u8(32), u8(43), u8(32), u8(36)};
    let e = loan_write(folded) { |f| loan_read(strange) { |r| answer(array_span(r), f) } };
    assert(e == i64(-1003));
    let large = Array<u8,21>{
        u8(57), u8(57), u8(57), u8(57), u8(57), u8(32), u8(42), u8(32), u8(57), u8(57), u8(57), u8(57), u8(57), u8(32), u8(42), u8(32),
        u8(57), u8(57), u8(57), u8(57), u8(57)
    };
    let g = loan_write(folded) { |f| loan_read(large) { |r| answer(array_span(r), f) } };
    assert(g == i64(-6));
}
