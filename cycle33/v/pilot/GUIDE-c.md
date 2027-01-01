# The C tools in two pages

Strict C17: `gcc-14 -std=c17 -Wall -Wextra -Wpedantic -Werror` must accept the source. The compiler proves almost nothing about memory, so what the guarantees need must come from the tools below. Each has its own limit. Choose per function: a small function with a clear contract is far easier to prove than a long one.

## 1. Frama-C WP: a proof for all inputs, function by function

Write contracts and loop invariants in ACSL comments in the source itself.

```c wp
#include <stdint.h>
#include <stddef.h>
/*@ requires \valid_read(s + (0 .. n - 1));
    assigns \nothing;
    ensures \result <= n;
    ensures \result < n ==> s[\result] == x;
    ensures \forall integer k; 0 <= k < \result ==> s[k] != x; */
size_t find(const uint32_t *s, size_t n, uint32_t x)
{
    /*@ loop invariant 0 <= i <= n;
        loop invariant \forall integer k; 0 <= k < i ==> s[k] != x;
        loop assigns i;
        loop variant n - i; */
    for (size_t i = 0; i < n; ++i)
        if (s[i] == x)
            return i;
    return n;
}
/*@ requires cap <= UINT64_MAX;
    requires \valid(out);
    assigns *out;
    behavior fits: assumes a + b <= cap; ensures \result == 1 && *out == a + b;
    behavior not:  assumes a + b > cap;  ensures \result == 0 && *out == \old(*out);
    complete behaviors; disjoint behaviors; */
int add_below(uint64_t a, uint64_t b, uint64_t cap, uint64_t *out)
{
    if (a > cap || b > cap - a)
        return 0;
    *out = a + b;
    return 1;
}
```

`frama-c -wp -wp-rte -warn-unsigned-overflow -wp-prover alt-ergo,z3 -wp-timeout 20 file.c` . `-wp-rte` adds the checks for access and arithmetic. `Proved goals: 32 / 32` is a proof under the `requires` of each function: prove these at every call. A goal that is not proved is not a refutation: strengthen the invariant, or split the function. For a function without a body (the host's), write a contract: it is a premise. WP knows little about `malloc` and `free`; use CBMC for ownership, or state ownership in your own model and say how it matches.

`frama-c -eva -eva-precision 3 file.c` runs the program on abstract values from `main` and lists every possible run-time error as an alarm. No alarm is a proof, for the inputs and the host functions that you gave it.

## 2. CBMC: every path, up to a bound

```c cbmc
#include <stdint.h>
#include <stdlib.h>
typedef struct { uint32_t *a, *b; } two;
int make(two *t, size_t n)
{
    uint32_t *a = malloc(n * sizeof *a);
    if (!a)
        return 0;
    uint32_t *b = malloc(n * sizeof *b);
    if (!b) {
        free(a);
        return 0;
    }
    t->a = a;
    t->b = b;
    return 1;
}
#ifdef __CPROVER__
size_t nondet_size(void);
void proof_make(void)
{
    two t = {0};
    size_t n = nondet_size();
    __CPROVER_assume(1 <= n && n <= 4);
    if (make(&t, n)) {
        t.b[n - 1] = 1;
        free(t.a);
        free(t.b);
    } else {
        __CPROVER_assert(!t.a && !t.b, "a failure leaves the old value");
    }
}
#endif
```

`cbmc --function proof_make --unwind 6 --unwinding-assertions --bounds-check --pointer-check --pointer-overflow-check --signed-overflow-check --unsigned-overflow-check --conversion-check --div-by-zero-check --memory-leak-check --malloc-may-fail --malloc-fail-null file.c` . Free values come from functions without a body named `nondet_…`. `VERIFICATION SUCCESSFUL` covers every path for the sizes that you allowed, with every `malloc` failing or not. It says nothing beyond them. On failure, `--trace` shows a run. To cover your own code under the host's faults, write small stand-ins for the host functions that return free values.

## 3. Why3, Z3, Alt-Ergo: facts about your design

```why3
theory Words
  use int.Int
  goal step: forall i n: int. 0 <= i < n -> 1 + 6 * i + 6 <= 1 + 6 * n
end
```

`why3 prove -P z3 file.mlw` or `-P alt-ergo`. `Valid` is a proof of the statement, not of the source: say which lines of the source it speaks about.

## 4. Diagnostics

`gcc-14 -fanalyzer -c file.c` reports some leaks and double frees. `-fsanitize=address,undefined` finds errors on the paths that ran. Neither is a proof.
