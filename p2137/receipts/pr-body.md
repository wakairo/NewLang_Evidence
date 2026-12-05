## Scope

Complete the ordinary direct-call rule for a straight-line, nonrecursive graph rooted at `fn main() -> unit`. Formals may be any supported number and order of exact, dependency-free core `u8` and `usize` Copy values. Typed literals, local/formal Copy values, and nested ordinary calls can supply actuals. These functions can return a scalar or unit. The same rule covers tails, explicit Return, binding, later Copy, forwarding, and discard.

The C17 plan uses the real CHECK-owned BODY for each registered invocation and maps its actual result packages to the fresh formal slots. C lowers each actual to a separate full expression, in source order, before the ordinary call. The emitted function uses its actual parameters and locals. The plan is private to the existing source CLI. Existing C17 paths take precedence. The addition covers no arithmetic, control-flow branch, field, loan, recursion, or indirect call.

## Evidence

On unmodified start and adopted main, all three FIRST positives passed CHECK and exited 4 at C17. The same rule covers the two-argument result, nested mixed-arity forwarding, multi-argument unit call, and a separate five-argument case with unused actuals, a usize result, and discard. The unary control's original 940 C bytes are identical. Wrong arity, wrong type, and lexical shadowing still reject at CHECK. The adjacent conditional still rejects at C17 with zero stdout and preserves a pre-existing named output file.

Selected CTest passed in GCC Release, Clang ASan/LSan, and Clang UBSan. Strict GCC and Clang O0/O2 test both unmodified generated C and a trace of real call order, positional values, results, and remaining caller Copies. The existing fault harness exhausts registration and actual CHECK allocation failures with retry on the same context.

Trial receipts and full FIRST in #2137.
