# P2163 exact qualification

Candidate 8effeb35f3c494497b2c5c17338b40de86054fbc, tree
8d378f736f349adbe6791b3149a050702320f787, parent
726e91348fde775694194b318a9013dd70071ec6. Six paths, test-only. The
35,528-byte full-index binary diff has SHA-256
c49e895b5a40c84adf8ca5ddbed3931044ccf1d90b10398b2e0e2cebc100dfc2.

- History. Git readback confirmed all four proof files at P605's fixed commit.
  The exact Draft17.46 preimage and unchanged scripts produced the original
  projected and historical digests. Genuine passed, 46 projection controls
  and 23 original P634 hash controls rejected. The CTest passed at depth one
  with the original commit absent and the standalone run passed in a
  test-input export without a checkout. A corrupted pack rejected.
- Live. Both positives match the original public values, C17 bytes and
  strict plain/observed O0/O2 results. All four mixed inputs retain the prior
  refusal diagnostics and zero emitted C. Eight named-output commands
  preserve the existing sentinel or absent path and the directory contents.
- Isolation. The original two CTests failed under the unrelated header
  comment. Both passed under the same comment on the candidate. The live
  header was restored in both scratch checkouts.
- Impact. Both configured registries contain 1,470 names with equal properties,
  including two approved T991 entries. CMake codemodels and compile commands
  match across 390 build targets. The two changed CTest commands and the
  runtime file edges are in raw/full/impact.json. The P633 runtime import
  added p713_public_probe to the 20 explicit focused build roots in
  raw/full/runtime-companions.json. No Production file or Required setting
  enters the diff. Original P596 files and registrations remain fixed.
- Exact local execution. GCC Release frontend 1,470/1,470 in 530.89s.
  ASan/LSan 41/41 in 63.75s and UBSan 41/41 in 40.12s.
  Pinned formatter passed. LLVM C API and full sanitizer matrix are hosted
  phases. The P1098/P1107 archive-only commands stop on the same missing
  module on current base and candidate. Both pass on their respective
  recorded original PR pins. Existing registered P1098 tests passed on the
  candidate.
- First-run evidence. The archive keeps the old Required failure, the
  isolated baseline comment failures, and local qualification setup faults.
  A shallow test first mistakenly expected the preimage blob to be absent
  even though it is the current header blob. The corrected checks verify
  absence of the old commit plus a checkout-free export. The first ASan
  run lacked the P713 companion target, the first named output command used
  the wrong flag, and a build launcher was edited during execution. These
  stops were retained and the final qualification used the fixed launcher
  and complete target list.
