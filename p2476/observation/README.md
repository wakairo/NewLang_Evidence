# 観測の移行（17件）· 2026-12-24

候補は Compiler commit `ac54269`（#2482 の2つ目の変更）。GCC 14.2 Debug、LLVM 23.1.3。

- `old_mutants.py CHECKOUT BUILD CC`：以前の試験が作っていた「わざと壊した生成C」50件を、文面を変えずに新しい観測へ通す。壊していない版が期待どおりの記録になることも確かめる。結果は `old-mutants-{gcc,clang}.txt`（両者は同じ）。37件を検出。検出しない13件のうち12件は、旧いhookを空にすると壊していない版と機械語が同じ。残る1件（`handoff` の `wrong_callee_tail`）は、どのノードにも現れない値だけの違い。
- `candidate-ctest.log.gz`：候補の全1,709件。失敗は `p694`（rootで走らせたため。一般ユーザーでは合格）だけ。
- `suppressed-ctest-{1,2}.log.gz`：旧経路を抑止した候補の全1,709件。作業環境の停止で1回目が1,665件で切れ、残り44件を2回目に流した。`failed-suppressed.txt` が失敗12件（C17生成で止まる11件と `p694`）。
- `loc.sh`、`loc2.sh`：17件を、compiler、GCC／Clang、sanitizerを変えて直接流す。
