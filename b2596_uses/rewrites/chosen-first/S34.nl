fn narrow(x: i64) -> Option<i32> {
    if (x > i64(2147483647)) { return Option<i32>::None; } else { };
    if (x < i64(-2147483648)) { return Option<i32>::None; } else { };
    Option<i32>::Some(i32(x))
}
fn finish(stack: span<read,i32>, depth: usize) -> Step {
    if (len(stack) == usize(0)) { return Step::Missing; } else { };
    if (depth == usize(0)) { return Step::Missing; } else { };
    if (depth != usize(1)) { return Step::Extra; } else { };
    Step::Finished(read(element(stack, usize(0))))
}
fn take_token(stack: span<write,i32>, depth: usize, token: Token) -> Step {
    let divides = match token {
        Number(n) => {
            if (depth >= len(stack)) { return Step::Full; } else { };
            store(element(stack, depth), n);
            return Step::Depth(depth + usize(1));
        },
        End => { return finish(stack, depth); },
        Divide => { true },
        Add => { false },
        Subtract => { false },
        Multiply => { false },
    };
    operate(stack, depth, token, divides)
}
