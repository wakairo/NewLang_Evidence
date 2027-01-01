# Pank in three pages

Pank compiles to C17. The compiler accepts a program only when it can prove that no access leaves its range, nothing is used after release, nothing leaks, and no arithmetic wraps. If it cannot see the proof, it refuses even a right program: put a comparison just before the place that needs it. Choose data structures and algorithms as freely as in C. For more, use `spec` (list of sections), `spec 18.1` (one section), `spec -s word word` (search).

## 1. Syntax that differs from C

```pank
struct Point { x: usize, y: usize }            // comments are // only. No constants: use a function
fn limit() -> usize { usize(1000000) }
fn grade(n: usize) -> u8 {                     // every number has its type: u8(65), usize(0)
    if (n > limit()) { return u8(0); } else { unit };      // 1. `if (c)`: the parentheses are required. 2. `else` is required
    if (n == usize(1)) { u8(1) } else {                     // 3. no `else if`: put the next `if` inside `else { }`
        if (n == usize(2)) { u8(2) } else { u8(3) }         // the last expression, without `;`, is the value
    }
}
fn middle(a: u64, b: u64) -> u64 { { a / u64(2) + b / u64(2) } + { a % u64(2) + b % u64(2) } / u64(2) }   // 4. group with { }, never ( )
fn count(s: span<read,u32>, x: u32) -> usize {
    loop (i = usize(0), n = usize(0)) {                     // 5. the only loop. What changes is a loop variable,
        if (i >= len(s)) { break n; } else { unit };        //    and `continue(...)` passes all of them, in order
        let hit = read(element(s, i)) == x;                 // 6. `let` cannot be assigned again
        continue(i + usize(1), if (hit) { n + usize(1) } else { n });
    }
}
fn far(p: Point) -> bool { p@x > usize(9) || p@y > usize(9) && p@x > usize(3) }     // 7. a field is `@`
```

An `if` used as a statement ends with `;` after its `else { unit }`. Operators bind as in C, `!` exists, `<<` and `>>` take a `usize` count, and there is no `&` or `|` on numbers: use `%` and `/`. Convert with `usize(x)`, `u64(x)`, `u8(x % u32(256))`; a narrowing needs a visible range. `read`, `store`, `take`, `replace`, `swap`, `len`, `element` are built in: do not give these names to your functions. Recursion and nested loops are allowed.

## 2. Arithmetic, `Option`, `sum`, `match`

```pank
fn add_below(a: u64, b: u64, cap: u64) -> Option<u64> {     // compare first, in a form that cannot wrap itself
    if (a > cap) { return Option<u64>::None; } else { unit };
    if (b > cap - a) { return Option<u64>::None; } else { unit };
    Option<u64>::Some(a + b)
}
sum Door { Shut, Open(u32) }
fn wait(d: Door) -> Door {
    match d {                                               // every case, or it is refused
        Shut => { Door::Shut },
        Open(sec) => { if (sec >= u32(30)) { Door::Shut } else { Door::Open(sec + u32(1)) } },
    }
}
```

`assert(i < n);` gives the compiler a fact that you know. It stops the program if it is false, so it is a promise that you must be able to justify. Inside it: numbers, names, `len(s)`, arithmetic, comparisons. An `if` that returns the answer the task asks for needs no promise.

## 3. Ownership: acquire, lend, release

```pank
struct Pile { data: HeapArray<u32>, used: usize }           // a struct may own arrays, next to plain numbers
fn copy_all(to: span<write,u32>, from: span<read,u32>) -> bool {
    if (len(from) > len(to)) { return false; } else { unit };
    copy_elements(subspan(to, usize(0), len(from)), from);   // subspan(s, start, length). Equal lengths
    true
}
fn two(n: usize) -> bool {                                   // release what you hold on every way out, once
    let a = match try_heap_array<u32>(n) { None => { return false; }, Some(x) => { x }, };      // zero-filled
    let b = match try_heap_array<u32>(n) { None => { release_heap(a); return false; }, Some(x) => { x }, };
    loan_write(a) { |r| let s = array_span(r); if (usize(0) < len(s)) { store(element(s, usize(0)), u32(7)); } else { unit }; };
    let same = loan_read(a) { |r| loan_write(b) { |w| copy_all(array_span(w), array_span(r)) } };
    release_heap(b);
    release_heap(a);
    same
}
fn grow(p: ref<write,Pile>, n: usize) -> bool {              // keep an owner in place, and swap in the new one
    match try_heap_array<u32>(n) {
        None => { false },                                   // the old one is untouched
        Some(big) => {
            let ok = loan_write(big) { |w| copy_all(array_span(w), array_span(p@data)) };
            if (ok) { release_heap(replace(p@data, big)); } else { release_heap(big); };
            ok
        },
    }
}
fn push(p: ref<write,Pile>, x: u32) -> bool {
    let used = read(p@used);
    if (used > limit()) { return false; } else { unit };
    let room = { let s = array_span(p@data); len(s) };
    if (used >= room) { if (!grow(p, used * usize(2) + usize(16))) { return false; } else { unit } } else { unit };
    let s = array_span(p@data);
    if (used >= len(s)) { return false; } else { unit };
    store(element(s, used), x);
    store(p@used, used + usize(1));
    true
}
```

- `loan_read(x) { |r| … }` and `loan_write(x) { |w| … }` lend an owner for the braces only. Inside them you cannot `return`, nor `break` or `continue` an outer loop: give back a value, and decide outside.
- An owner cannot be a loop variable. Put the owners in one `struct`, lend it with `loan_write`, and let the loop and the functions work on the `ref<write,…>`. Use `replace` to change an owner inside. End the braces of any `span` taken from the old one first. In this version, `replace` exchanges one `HeapArray`, not a whole `struct` that owns arrays (`swap` is for plain data), and a field of a field (`p@a@b`) does not compile: make each array a direct field of the one `struct` you lend.
- `let Pile { data, used } = p;` takes a struct apart. After that, or after passing an owner to a function, the old name is gone.
- A `span` can be a parameter, but not a result, a field or a loop variable. Keep a position as a number, and compare again when you use it. Elements are numbers, `bool`, or structs of these. An array of length 0 is allowed.

## 4. C functions, in and out

```pank
unchecked extern(c) fn host_next(index: u64) -> u64;         // what you call. Its behaviour is a premise, not a proof
unchecked extern(c) fn host_put(kind: u64, value: u64) -> unit;

export(c) fn guide_main() -> unit {                          // what C calls
    match try_heap_array<u32>(usize(4)) {
        None => { host_put(u64(1), u64(0)); },
        Some(first) => {
            let pile = Pile { data: first, used: usize(0) };
            loan_write(pile) { |p|
                loop (i = u64(0)) {
                    if (i >= u64(10)) { break unit; } else { unit };
                    let ok = push(p, u32(host_next(i) % u64(1000)));
                    host_put(if (ok) { u64(0) } else { u64(1) }, u64(read(p@used)));
                    continue(i + u64(1));
                }
            };
            let Pile { data, used } = pile;
            release_heap(data);
        },
    }
}
```

## 5. The compiler

`newlangc --check --errors=some candidate.nl` checks. Add `--contracts=check --emit-c-library /tmp/out candidate.nl --c-header /ref/pilot_abi.h` to get `/tmp/out.c`, which other tools can read. Correct the first message first: later ones may go away with it.

| Message | What to do |
| --- | --- |
| `P13-IF-OPEN`, `P13-IF-ELSE-BLOCK` | Parentheses around the condition; `else { if … }` |
| `SPAN-ELEMENT-BOUNDS`, `SPAN-SUBSPAN-BOUNDS` | Compare the position or the length with `len` just before |
| `…-PRECISION` | No visible proof that the arithmetic fits: compare with the limit first |
| `P5-SCOPE-OBLIGATION` | Something you hold is not released on that way out |
| `P3-USE-AFTER-CONSUME` | It was released, or given away, before |
| `P6-EXHAUSTIVENESS` | A case is missing in `match` |

Acceptance covers the memory and arithmetic of every path, for what the source does. It does not cover whether the answers are right, whether an `assert` can fail, what the C functions do, or whether a loop ends. For those, state the fact you need and prove it with a tool.

## 6. Proofs about the C that was made

`frama-c -wp` proves facts for all inputs, about the same C that runs. Write the contracts with a script under `evidence/`, because the C is made anew after each change. A field `data, used` becomes `f0, f1`, a `HeapArray` has `data, length`, and functions and locals have numbers: find them by their shape. An `assert` becomes `abort()`; with the contract `requires \false` for `abort`, a proof shows that it never fails. The contract of a C function is a premise. `assigns` says what may change, and so what a failure leaves alone.

```pank wp
unchecked extern(c) fn host_digit(index: u64) -> u64;         // premise: the answer is below 10
struct Pile { data: HeapArray<u32>, used: usize }

fn put(p: ref<write, Pile>, i: u64) -> bool {
    let used = read(p@used);
    let s = array_span(p@data);
    if (used >= len(s)) { return false; } else { unit };
    let d = host_digit(i);
    assert(d < u64(10));
    store(element(s, used), u32(d));
    store(p@used, used + usize(1));
    true
}

export(c) fn put_main() -> u64 {
    match try_heap_array<u32>(usize(4)) {
        None => { u64(0) },
        Some(first) => {
            let pile = Pile { data: first, used: usize(0) };
            let ok = loan_write(pile) { |p| put(p, u64(0)) };
            let Pile { data, used } = pile;
            release_heap(data);
            if (ok) { u64(1) } else { u64(0) }
        },
    }
}
```

```python wp
import re
c = open("/tmp/out.c").read()
def contract(shape, text):                                     # puts `text` before the one function of this shape
    global c
    m = re.search(shape, c)
    c = c.replace(m[0], "\n/*@ " + text(*m.groups()) + " */" + m[0])
    return m[1]
c = c.replace("\nuint64_t nl_extern_out", "\n/*@ requires never: \\false; */ void abort(void);\nuint64_t nl_extern_out", 1)
contract(r"\nuint64_t (nl_extern_out_host_digit)\(.*;", lambda f: "assigns \\nothing; ensures \\result < 10;")
wrap = contract(r"\nstatic uint64_t (\w+)\([^*\n]*\)\n\{(?=[^}]*host_digit)", lambda f: "assigns \\nothing; ensures \\result < 10;")
def put_text(f, p):
    cells = f"((uint32_t *){p}->f0.data)"
    return f"""requires \\valid({p}) && {p}->f0.length <= 0x1fffffffffffffff;
    requires \\valid({cells} + (0 .. {p}->f0.length - 1)) && \\separated({p}, {cells} + (0 .. {p}->f0.length - 1));
    behavior full: assumes {p}->f1 >= {p}->f0.length; assigns \\nothing; ensures \\result == 0;
    behavior room: assumes {p}->f1 < {p}->f0.length; assigns {p}->f1, {cells}[{p}->f1];
                   ensures \\result == 1 && {p}->f1 == \\old({p}->f1) + 1;
    complete behaviors; disjoint behaviors;"""
put = contract(r"\nstatic _Bool (\w+)\(\w+ \*const (\w+), [^)]*\)\n\{", put_text)
open("/tmp/put.c", "w").write(c)
print(f"{wrap},{put}")
```

After `newlangc` has written `/tmp/out.c`: `frama-c -wp -wp-rte -warn-unsigned-overflow -wp-model Typed+Cast -wp-no-filter -wp-prover alt-ergo,z3 -wp-timeout 20 -wp-fct $(python3 evidence/put.py) /tmp/put.c` gives `Proved goals: 39 / 39`. Leave out `-wp-no-filter` and facts that are needed can be dropped. A loop needs `/*@ loop invariant …; loop assigns …; loop variant …; */` before its `for (;;)`, which also shows that it ends. Each `requires` must hold at every call: prove it there, or say which fact the Pank compiler checked. WP knows little about `malloc` and `free`: releasing is what the compiler checks.

Otherwise: `cbmc` covers every path of the C up to a bound, and `why3 prove -P z3 file.mlw` or `-P alt-ergo` proves facts about your design, not about the source: say which lines they speak about.
