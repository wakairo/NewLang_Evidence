# Advisor probes at NewLang_Compiler main 755ffe8b (after cycle 34 and #2684)

2027-01-02 JST. Compared: 5b1a13b0 (tag compiler-minus-0.7.1), f0115b33 (close of cycle 34), 755ffe8b. Release build, GCC 14, frontend only. Not reviewed by Track F.
Result columns: `--check`/`--emit-c17-to` exit codes for the three versions in that order.

- **old-probes-rerun.txt** (431 files of earlier advisor probes): 23 newly pass `--check`, 0 newly refused. 22 of them also emit C; `rp_extern` needs a header. The 22 ran with no failure and with allocation 1 to 6 failing, ASan + UBSan: 154 runs, no report.
- **new/** (owners that come out of a loop, `if`, `match`, `break`, early return; content, old pointer, right to write): no wrong program passes on 755ffe8b. f0115b33 accepts 3 wrong ones (`right_loop_BAD`, `right_swap_BAD`, `right_domain_nested_BAD`), all #2684. The `relation_number` pair tests nothing (type refused). `content_after_loop_ok`, `content_nested_ok`, `content_grow_ok` are refused (`SPAN-ELEMENT-BOUNDS`); no ruling asked.
- **nest1..6**: loops that replace an owner, nested. 12, 37, 45, 180, 801 ms; 6 levels: `P11-BODY-WORK-LIMIT`.
- **cycle34/v/walls**: 1, 2, 3, 4, 6 with `ptr` pass on 755ffe8b; 5 is refused (`P7-SINGULAR-REF-PRECISION`).
