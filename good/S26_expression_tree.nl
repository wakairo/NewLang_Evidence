struct Term { op: u8, left: usize, right: usize, value: i64 }
sum EvalError { DivideByZero, Overflow, BadTree, }

fn fail(e: EvalError) -> Result<i64,EvalError> {
    Result<i64,EvalError>::Err(e)
}

fn done(v: i64) -> Result<i64,EvalError> {
    Result<i64,EvalError>::Ok(v)
}

fn apply(op: u8, a: i64, b: i64) -> Result<i64,EvalError> {
    if (a < i64(-3000000000) || a > i64(3000000000) || b < i64(-3000000000) || b > i64(3000000000)) {
        return fail(EvalError::Overflow);
    } else { };
    if (op == u8(43)) { return done(a + b); } else { };
    if (op == u8(45)) { return done(a - b); } else { };
    if (op == u8(42)) { return done(a * b); } else { };
    if (op == u8(47)) {
        if (b == i64(0)) { fail(EvalError::DivideByZero) } else { done(a / b) }
    } else { fail(EvalError::BadTree) }
}

fn eval(terms: span<read,Term>, at: usize, depth: u32) -> Result<i64,EvalError> {
    if (at >= len(terms) || depth == u32(0)) { return fail(EvalError::BadTree); } else { };
    let term = read(element(terms, at));
    if (term@op == u8(0)) { return done(term@value); } else { };
    let a = match eval(terms, term@left, depth - u32(1)) {
        Ok(v) => { v },
        Err(e) => { return fail(e); },
    };
    let b = match eval(terms, term@right, depth - u32(1)) {
        Ok(v) => { v },
        Err(e) => { return fail(e); },
    };
    apply(term@op, a, b)
}

fn number(v: i64) -> Term {
    Term { op: u8(0), left: usize(0), right: usize(0), value: v }
}

fn binary(op: u8, left: usize, right: usize) -> Term {
    Term { op: op, left: left, right: right, value: i64(0) }
}

fn outcome(r: Result<i64,EvalError>) -> i64 {
    match r {
        Ok(v) => { v },
        Err(e) => {
            match e { DivideByZero => { i64(-1001) }, Overflow => { i64(-1002) }, BadTree => { i64(-1003) }, }
        },
    }
}

fn main() -> unit {
    let terms = Array<Term,9>{
        number(i64(7)),
        number(i64(5)),
        number(i64(-12)),
        binary(u8(43), usize(0), usize(1)),
        binary(u8(42), usize(3), usize(2)),
        binary(u8(43), usize(3), usize(2)),
        binary(u8(47), usize(4), usize(5)),
        number(i64(4000000000)),
        binary(u8(45), usize(7), usize(0))
    };
    let product = loan_read(terms) { |r| outcome(eval(array_span(r), usize(4), u32(10))) };
    assert(product == i64(-144));
    let divided = loan_read(terms) { |r| outcome(eval(array_span(r), usize(6), u32(10))) };
    assert(divided == i64(-1001));
    let large = loan_read(terms) { |r| outcome(eval(array_span(r), usize(8), u32(10))) };
    assert(large == i64(-1002));
    let deep = loan_read(terms) { |r| outcome(eval(array_span(r), usize(6), u32(2))) };
    assert(deep == i64(-1003));
}
