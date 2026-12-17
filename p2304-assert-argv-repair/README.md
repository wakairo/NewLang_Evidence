# Track P #2304 repair evidence

Owner: sole Track P. Authority: C CHANGES REQUIRED comment 7796620251.
Original Draft HEAD: ab1a1879068a69101a65a72af6caa0da5ab58c59; repair: 9d48de463a7220e63347696bc581576e067d7063.
Original issue FIRST and raw prepublication work: Evidence ref archive/p2304-contracts-assume-20261217, commit af8430373ca35096c03f62d2aa605d4ecaf00c43. This cohort is the new repair's first RED and final evidence. It does not replace or edit that earlier archive.

Original hosted run 49985646949: original/job-154076957196.log (ASan) and job-154076956876.log (UBSan). Original local ASan p1123 and p1208 both had exact argc-array overflow at src/main.c:7132. Original UBSan p1208 stopped during pre-injection census, so only final UBSan pass is attributed here. Original §8.4 control source/diagnostic/status/bytes are under original/contract-red and contract-source. The grouped arithmetic operands were accepted by CHECK in default/check/assume on the initial HEAD; their raw source and output are unchanged in this cohort.

Final repair avoids writing to caller argv, and rejects arithmetic in assert P at CHECK for all modes. Existing selected arithmetic outside P, comparison, logical, Copy and fixed field conditions remain covered. No false assume native execution. Normal broad CTest: 82/82; rebuilt fixed HEAD normal focused: 9/9; fixed HEAD ASan/LSan: 9/9; fixed HEAD UBSan: 9/9. CTest runs include p1123, p1208, p694 named output, p2271, p2277 and p2304. Option A separate code-first review: PASS (option-a-review.txt). Natural CI launched on new Draft HEAD; status at observation was in progress. Final remote ref/PR/commit/synthetic facts are in public-pin.json, job IDs in public-ci.json.

The full-index patches are repair-full-index.diff (old public HEAD to repair HEAD) and combined-full-index.diff (protected base to repair HEAD). Test outputs in final-address and final-undefined include p1208 census/actual probes. Only these bounded raw inputs and receipts are archived; builds/SDKs are reproducible and excluded. No credentials or signed download URL are included.
