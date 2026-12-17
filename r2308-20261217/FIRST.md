# R FIRST — premeasurement prediction

Fixed at 2026-12-17T07:47:19.929797+00:00; author/executor: independent Track R agent / root/r2308_first. Target: protected main affe22b01503b7b839115e7e75caf8e99783ff94. Normative version: Pank Minus 0.8, docs/reference/CURRENT_SPEC.md -> NewLang_v0_spec.md, blob 489b8ca8b421137c810cb86e22d5a0b9c15f660c, at target. PREP only; no candidate or compiler observation.

| source | predicted static outcome | predicted semantic observation |
| --- | --- | --- |
| r01_read_forward.nl | accept | scoped read returns usize(7); forwarded result remains 7; assert true |
| r02_store_then_read.nl | accept | store returns unit; later read returns usize(9); assert true |
| r03_replace_old_new.nl | accept | replace returns old usize(4); later read returns new usize(9); both asserts true |
| r04_read_mode_reject.nl | reject | store requires write ref but binder is read ref; no checked C output |
| r05_ref_escape_reject.nl | reject | loan-bound ref as normal result fails scope-exit compatibility before receiver/read; no checked C output |

Evaluation and discrimination: loan body is evaluated once; each call argument is evaluated once in source order. The positive sources put assertions after the loan boundary to distinguish forwarding and updated current value. In r03, old and current are asserted separately, distinguishing a stale update from an incorrect old-result return. The negative modes are semantic refusal, not a runtime value expectation. A passing --check for r04/r05 or rejected --check for r01/r02/r03 is a mismatch. For accepted sources, --check alone establishes static acceptance; runtime C17 checks, if available in the later release, should use contracts=check so false assertions trap. Record raw stdout, stderr, exit code, compiler exact HEAD, command, and source SHA for each later observation.

Scope and rights: x is a live direct lexical local of type usize. loan_read gives a scoped ordinary read ref; loan_write gives a scoped ordinary write ref. read copies a Copy usize. store needs write access and Discardable(usize); replace needs write plus old-value read access and returns old. These transitions preserve x's incarnation. Each binder expires at its loan body exit. Returning r across that exit is invalid. The unit result of store and scalar old result of replace contain no ending-loan dependency. No implicit borrow, exclusive authority, or lifetime-ending operation is claimed.

Source and oracle originals are in the isolated directory and identified by manifest.json. This FIRST record is frozen before any candidate fetch or compiler run. Further equipment-local changes, if necessary, must preserve these original bytes and follow Process §7.6 after FIRST.
