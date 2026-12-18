# #2316 | Track P evidence

The frozen P inputs are in cases/. Their exact sizes, SHA-256 digests,
first outcomes and native oracles are recorded in raw/FIRST.md:

https://github.com/wakairo/NewLang_Compiler/issues/2316#issuecomment-7826462285

raw/first-frozen/ contains the original CHECK, owned observer, C17,
named-output and native process receipts on 045f73826a62e121498523fb2580f7cc6b42ff98.
raw/first-base/ is the earlier exploratory baseline, separate from FIRST.
raw/after-named/ and raw/after-pointer/ are intermediate measurements.

raw/public-pin.json and raw/public-synthetic.txt record Draft PR #2318 on
0f3e847abcce898b8adccccba5591fcad358e141. raw/final.diff is the matching
22-path full-index diff. raw/initial-ci.json records the natural PR runs
when their initial jobs were observed.

raw/final-gcc/ and raw/final-clang/ replay the 14 frozen inputs using freshly
built final-tree compiler and observer binaries. branch-write-ref.nl is an
additional branch/caller loan control. The normal, Address/LeakSanitizer and
UndefinedBehaviorSanitizer JUnit receipts record only selected local runs.
The Required CI runs cover the full matrix. The public corpus here belongs
to P; #2315 keeps custody of its independent sources and oracles.

From this directory, replay.py takes compiler, observer, frozen input
directory, a new raw output directory and a host C compiler. Build the
newlangc and p2227_observe targets in the pinned compiler worktree.
qualify.sh records the selected CTest invocations in each configured build.
