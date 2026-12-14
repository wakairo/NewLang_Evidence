## 旧FIRSTの oracle を Minus 0.9／0.8 へ対応づける

#2259 の旧FIRSTを固定資料として使用する。7入力・旧 oracle・実測ログ・判定は上書きしない。今回の表は新仕様候補を適用した場合の **期待**。再実行や新規の独立テスト作成は行っていない。 [旧FIRSTとSHA](https://github.com/wakairo/NewLang_Compiler/issues/2259#issuecomment-7696159014) · [旧FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2259#issuecomment-7696317390)

| 旧FIRST | Minus 0.9 の期待 | Minus 0.8 の期待（固定 bytes のまま） | 旧実測が届いた層 |
| --- | --- | --- | --- |
| 01 route ＋ | 同型 `u8` 比較を認め、局所 Copy と入れ子で 37／61／19。 | `assert` の predicate に関数呼出しがあるためsource を拒否する。式・値の課題を再観測するときは、call を先に局所 Copy に受ける別入力に同じ値の期待を付ける。 | CHECK 3、`USIZE-EQUALITY-SOURCE-PRECISION`。値は未観測。 |
| 02 wrong guard − | 拒否。別の実値 spare の非ゼロは divisor の非ゼロを意味しない。 | 同じ拒否。27／0 に至る実呼出しで必要な前提を示せない。 | CHECK 3、`USIZE-DIVISION-NONZERO`。意図した条件。 |
| 03 lane share ＋ | guard が働く lane 値とその不変 Copy は同じ評価済み値。期待 4／0／0。 | predicate 内の call が Deferred。値の課題の別入力では、call を先に局所 Copy に受けて照合する。 | CHECK 3、`USIZE-EQUALITY-SOURCE-PRECISION`。除算・値は未観測。 |
| 04 meter ＋ | field の同型 `u8` 比較を認める。Some で active (17,46)、inactive (17,17)。各 Some で実権限を一度だけ処理する。 | 同じ受理期待。predicate は既に選ぶ直接 local の固定 Copy field の値と比較。実 `LifetimeDomain` 型の `life` を排他貸出しし、actual ref の `read`／`replace` は §17.4 の条件を満たす。None から Some の実値を推定しない。 | CHECK 3、`USIZE-EQUALITY-SOURCE-PRECISION`。実値・状態・終了は未観測。 |
| 05 escaped loan − | 呼出し側 `u8 == u8` は適格。貸出の結果を透過した依存を追い、両腕から外へ出る参照を拒否する。 | 同じ期待。拒否の根拠は §13.8 の scope と依存。後続の ptr 化で先に escape した ref は修復されない。 | CHECK 3、`USIZE-EQUALITY-TYPE`。比較で停止し、escape の拒否は未観測。 |
| 06 pulse ＋ | `m8` literal と modular 加算、同型 `u8` の phase 比較、2回の carry。期待 27／8。 | predicate 内の call が Deferred。call を外へ出した別入力には 27／8 の期待を継承できる。 | CHECK 3、`P5-EXPECTED-EXPRESSION`。最初の `m8` literal で停止、反復未観測。 |
| 07 read-only update − | 呼出し側 `u8 == u8` は適格。read ref を Copy しても write capability は得られず、replace を拒否する。 | 同じ拒否。§17.4 により実 write capability と access が必要。 | CHECK 3、`P3-TYPE-MISMATCH`。予定の `copied_view` の操作位置。 |

0.9 で解消したのは **比較のsource適格性** の留保。0.8 の assertion 範囲の裁定により、旧正例3件は固定 bytes のままなら省略・置換による成功を数えず、受理を期待する別の入力を作る場合だけ oracle を独立に固定する。R05 を「仕様どおりの貸出拒否」に繰り上げない。旧結果の C17・strict C17・native は全件未実行のまま。 [0.9 の仕様候補](https://github.com/wakairo/NewLang_Compiler/pull/2261) · [0.8 の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7699940430)
