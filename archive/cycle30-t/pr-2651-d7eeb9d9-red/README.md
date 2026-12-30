# 第30回 #2651 先行HEADのCI記録

先行HEAD `d7eeb9d9ff01217fe4b3480f509dae5658b54f35`、基点 `e165edcdaee105632f821ff88d74baec78dddc5b`、仮合成 `3aa7f0dee7c485f23b59988117df2464462498f1`、tree `eaf9139279a36af9812c68387ea97e56e63b15e3`。仮合成の両親は基点、先行HEADの順。必須runは自然pull_requestの初回。 [対象PR](https://github.com/wakairo/NewLang_Compiler/pull/2651)

| 固定run | 観測した状態 | 物理jobの状態 |
| --- | --- | --- |
| [Compiler validation 52739040195](https://github.com/wakairo/NewLang_Compiler/actions/runs/52739040195) | in_progress | failure 1、in_progress 8 |
| [Compiler frontend/C17 reference (NO LLVM; PARTIAL) 52739040217](https://github.com/wakairo/NewLang_Compiler/actions/runs/52739040217) | in_progress | in_progress 1、success 1 |

Clang `163227332593` は実checkout `3aa7f0de`、Full、prefix `[]`。11:19:42 UTCに整形stepで失敗し、CTest stepはskipped。固定clang-formatが `src/c17_copy_call_internal.h` と `src/semantic_check.c` で計8件の整形診断を出した。 [Clang job](https://github.com/wakairo/NewLang_Compiler/actions/runs/52739040195/job/163227332593) · [原ログ抜粋](job-log-excerpts.json)

状態の採録は 2026-12-30T11:33:23.992833+00:00。メタデータに先行HEADの各実job、段階別の結果と観測時の最新attemptを保存した。 [個票](observation.json)
