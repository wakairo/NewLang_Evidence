# Step 0: the program as it is (REQUIREMENTS-0 and -1)

Tools: `./prove -warn-unsigned-overflow` (Frama-C/WP 25.0, Typed model, RTE; Alt-Ergo, Z3, CVC5) and CBMC 5.95.1 (`tmp/cb`, harness `tmp/g4.c`).
The last complete WP run (20 s per goal) proved 497 of 507 goals. After it, two lemmas were moved or replaced and only `unlink`, `fill` and `write_all` were run again (same 3 goals open); there was no complete run of exactly this file.
Not proved:
- 7 goals about `calloc`/`free` (`new_items`, `new_heads`, `run`): WP cannot express them; CBMC checks them.
- 2 assertions in `unlink`, branch `f.before != 0`: `heads_all` and `nexts_ok` (after taking a tag out of the middle of a chain, the chain is still in order).
- 1 assertion in `write_all`: `written` for the tags already written. Its three parts are proved in the three assertions just before it.
WP uses an assertion afterwards even if it is not proved. So everything that follows from these three depends on them.

| | Level | Tool | Under which assumptions |
| --- | --- | --- | --- |
| G1 | proved, except what rests on `unlink` (argued + tested) | WP; CBMC for the allocations | P1-P4; the 2 open assertions in `unlink` |
| G2 | proved, except what rests on `unlink` (argued + tested) | WP, unsigned wrap checked too (the hash no longer wraps) | same |
| G3 | argued | - | see below |
| G4 | proved | CBMC on `run`, every n and cap up to 2^62, every pattern of failing allocations | `read_all` and `write_all` replaced by stubs that return anything; they do not call `malloc`/`free` (read in the source) |
| G5 | proved, except what rests on `unlink` (argued + tested) | WP: a variant for every loop, no recursion, no trap | same as G1 |
| G6 | proved, except what rests on `unlink` and one assertion in `write_all` (argued + tested) | WP: contract of `run` | same as G1; P2 (at most 100,000 commands) |

Lower places:
- `unlink`, G1 G2 G5 G6, argued: the removed tag's `next` jumps over no tag of its slot, so the link that takes its place jumps over the removed tag only.
- `write_all`, G6, argued: `written` is by definition the conjunction of the three assertions proved just before it.
- G3, argued: both arrays come from `calloc`, every local has an initializer, `in` and `out` are initialized (P1). No tool checked this for every input; the gate ran its sanitizers.
- G6, answer 3: the contract of `run` does not say when 3 is returned. Argued: `code` stays 3 only if `items` or `heads` is NULL.
- The time (average m + b) is not a proved property: argued; a tag that is taken away leaves its chain at once.

Taken on trust:
- `admit P4` in `run`: the two arrays do not overlap each other, `in`, `out` or `used`.
- the contracts of `new_items`, `new_heads` (valid, `heads` all 0): used by WP; checked by CBMC for every size it can allocate (6 object bits: larger requests count as failed).
- CBMC's models of `calloc` and `free`; the C library behaves like them.
- WP's Typed memory model and its hypotheses (`__fc_errno` separate), Qed, and the three provers.
- `requires` of `run`: P1 and P2.

Changes to the program: index instead of pointer in `item`; one item per command; `D` unlinks at once; `calloc` with an overflow check for the items (before, `most * sizeof` could wrap for n near 2^62); hash modulo 4294967291; own loops for `memcmp`/`memcpy`.
Smoke tests for contradictory contracts were not run.
