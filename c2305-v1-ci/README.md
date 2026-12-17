# C #2305 V1 · first public CI failures

Owner: Track C. Draft PR #2305, candidate ab1a1879068a69101a65a72af6caa0da5ab58c59,
tree 3375bc41b3d780388e5e0d44d70eb361b01e4641, parent
35ad91426f859687f3e785a5d62c2d426c175f54, base
9af43bdada4a383ad5fa2fbf8f844f91614a3e20. Tested PR merge ref
0f7612a9c1f7130e9c753bda04b7e2b0aa2a06f1 has the same tree.

Original GitHub Actions ZIPs from attempt 1 of run 49985646949, downloaded from
the GitHub artifact endpoint through the connector.
- ASan job 154076957196, artifact 17085502015. p1208_oom.unit stopped at
  initial census. p1123_11-prefix-current_oom.unit reported an out-of-bounds
  write in its test argument array.
- UBSan job 154076956876, artifact 17085600072. p1208_oom.unit stopped at
  initial census. Fault injection did not start in that test.

ZIP bytes and original member paths are preserved. ZIP-MEMBERS.tsv gives the
per-member size and SHA-256. SHA256SUMS covers the archived files other than
itself. No local rerun is represented here.
[CI](https://github.com/wakairo/NewLang_Compiler/actions/runs/49985646949) ·
[C repair release](https://github.com/wakairo/NewLang_Compiler/issues/2304#issuecomment-7796620251) ·
[F FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2306#issuecomment-7796603168)
