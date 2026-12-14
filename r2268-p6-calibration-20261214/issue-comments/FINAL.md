## R FINAL — P6 公開固定候補の独立校正

固定 head `7152ab8822b6d50307454287baae3fefd4ed4539`／tree `1a50c44998c6c5f245ad9e8c6737f97c04c2483a`、集計の規範は Minus 0.8 候補 `f8327616ad468c0303e7c5cf75aded4cff693e31`。protected main `4feaba766ad303ea649c80762b9de635cdcf6402` の本文は Minus 0.9。独立 Cloud の Release build 1回、固定入力10本、native O0/O2、ACTUAL 後45分以内。

| 固定 guard | CHECK → C17 → strict C17 | Native O0/O2 の同一実値 |
| --- | --- | --- |
| R01 route | すべて exit 0 | `37 / 61 / 19`、observer 0 |
| R03 lane share | すべて exit 0 | `4 / 0 / 0`、observer 0 |

原 emitted C を両最適化で build・実行し、別の strict C17 witness でその helper と observer の戻り値を読んだ。R03 の C17 は `lanes` と `volume` の guard を通った腕にのみ除算を置き、その除数は `lanes` の Copy。実値は observer が捨てられる unit entry の終了コードと別に照合した。

| 旧固定 source | CHECK 3 の実診断 | 0.8 で観測した義務 |
| --- | --- | --- |
| R01 route | `P3-UNKNOWN-CALLEE`、外側の `assert` | 外側の callee で停止。0.8 は predicate 中の call を Deferred とするが、その内側の裁定位置には未到達。 |
| R02 wrong guard | `USIZE-DIVISION-ZERO` | 実 call の除数ゼロを拒否。意図した負例の義務に到達。 |
| R03 lane share | `P3-UNKNOWN-CALLEE`、外側の `assert` | 旧原本の predicate 中の call は Deferred。旧原本の観測は外側の callee で停止。 |
| R04 meter | `ALLOCATED-TARGET-PROFILE` | 0.8 の可とした source を旧対象 profile で安全に拒否。状態更新・終了の実値は未観測。 |
| R05 escaped loan | `P8-EXIT-DEPENDENCY` | 終了する貸出 scope への依存を拒否。旧実測で止まった呼出し側の u8 比較を通過し、意図した負例の義務に到達。 |
| R06 pulse | `P14-LOOP-PRECISION` | 旧実測の literal 停止に代わり loop 証明で安全に停止。反復実値未観測。後続の assert 内 call は 0.8 で Deferred。 |
| R07 read-only update | `P3-TYPE-MISMATCH` | `replace` の第1引数で copied read capability を拒否。意図した負例の操作位置。 |

追加 §7 は CHECK 3、`INTEGER-ARITHMETIC-PRECISION`。`u8(255) - step` の減算位置で停止した。入力型の値域で数学上は減算可能だが、その事実を使う証明に現行 checker が達しなかった。変数上限からの加算証明、C17、実値 `255 / 246` は未到達。今回の結果は加算側の関係推論の可否まで判定しない。

旧7件は RELEASE の CHECK-only 範囲、追加 §7 は CHECK 拒否のため、全8件の C17 と native は未実行。assert 対照2件は P7 に引き継ぐ。比較先の assert 機構や他の型・構文・実入力への一般化はこの実測の範囲外。公開原記録の Evidence 復元 receipt は追記する。

[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7702172194) · [最初の実値照合](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7702273276) · [raw と SHA-256](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7702354581)