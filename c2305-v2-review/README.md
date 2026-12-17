# C #2305 V2 · exact candidate qualification

Track C reviewed PR #2305 at 9d48de463a7220e63347696bc581576e067d7063,
tree b284c574de1bd59f342551b5867f8b91126eb3ac, parent
ab1a1879068a69101a65a72af6caa0da5ab58c59, protected base
9af43bdada4a383ad5fa2fbf8f844f91614a3e20.
The tested GitHub merge ref 562a16f91b4f8a61861b0a93a9c11fe02d3ec6e4
has the candidate tree and parents base then candidate.

- GitHub run 49991045095 attempt 1. Original ASan artifact 17087906697
  (job 154094521371) and UBSan artifact 17087536148 (job 154094521788).
  Each passed 85 CTests, including p1208_oom.unit and
  p1123_11-prefix-current_oom.unit. ZIP-MEMBERS.tsv describes exact original
  members. The prior failures remain in archive/c2305-v1-ci-20261217.
- Track C used a fresh isolated directory and GCC 14.2.0, Debug without
  LLVM, for the two new tests. c-focused.sh is the invocation script,
  c-focused.raw and c-focused.status are originals. Both contract mode
  integration and named-output failure integrity tests passed.
- C independently restored P's 327-member repair archive from GitHub
  (a78454665d95013a7152d6bb0582b00eed7ef5a7); manifest was
  1d4c37366a37e5abebd3abddb17a1eac526e12045dc883427c59a9054751d682.
  Both Git full-index patches matched the P handoff.

Sources: https://github.com/wakairo/NewLang_Compiler/actions/runs/49991045095
and https://github.com/wakairo/NewLang_Compiler/issues/2304#issuecomment-7797254016.
