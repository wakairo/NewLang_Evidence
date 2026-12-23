# 通常関数と所有者の移転を含む候補（Track C）

Compiler commit `a6643eb0500a2d402ff3f81be505113a4e4d91d7`、tree `4466290ebb5cf6bb2ec730df85274b489505a2ed` を独立した checkout で、GCC 14.2.0 Debug、`NEWLANG_FRONTEND_ONLY=ON`、`NEWLANG_SANITIZER=address` としてビルドした。

- p2463 の通常関数と所有者移転の2登録が成功した。 [試験出力](test.log)
- 原本、直接形、既存 helper 形、C の中間形は通常 CLI の CHECK と C17 生成を通過。strict GCC 14.2.0 O0/O2 の各7条件で、実値と解放列が56/56一致した。 [行別結果](native.json)
- 追跡入力2件は基線と候補の両方で CHECK exit 3 で、最初の診断だけが変わった。元の規則との照合と全件回帰を公開前に行う。 [ASan コーパス](corpus.log) · [同じ入力での CHECK 観測](diagnostic-delta.json)

基線と中間形の出所は [前の C 観測](../c-call-candidate/README.md) に記録した。ここで確認したのは固定した C 対照と登録試験の結果。独立 R の新規入力は別の計測で扱う。
