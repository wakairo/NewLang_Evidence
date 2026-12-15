# P2287 ordinary Return and conversion repair

The protected baseline is d731d6f12ef697d7a71031122d5d105c5e3ee615. The original reproduction uses f1e866041bcba08ce8e57b1057e31c9d43a78b6f. The final candidate is da90ed7be5000f1350dc95a4a2a21529a8af2df1, tree e365d49107dbf9dbb4f036dc63a9660438d71089.

- `authority/` contains the separate GET receipts for the withdrawal, C repair, P ACTUAL, and P FIRST.
- `first/` contains the original independent inputs and oracle, CHECK/owned/C17 status and streams, and separately labeled prototype observations. The original scope was pinned before production edits.
- `targeted-gcc/` and `targeted-clang/` preserve the intermediate single-bound signed subtraction refusal. Its guard excluded the low side only, so the definition could still reach a result over the i8 upper limit. The final regression retains that refusal and adds the two-bound positive.
- `final/` contains the final-tree compiler and native verification. The full frontend/C17 test output, inventory and status are under `final/full-normal/`. `final/prior-matrix-compatibility.json` compares the original 58 controls with the corresponding final-tree stdout bytes and statuses.
- `publication/` contains the normal push receipt, actual remote target and natural CI identities.
- `candidate.diff` is the 7,210-byte follow-up; `combined.diff` is the 110,741-byte difference from the protected base.

The retracted carry write-loan measurements have their own adjacent cohort. The earlier immutable FIRST, first qualification, and multi-carry repair cohorts remain at their original pinned commits.
