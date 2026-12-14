## R FINAL — fixed-source reach at CHECK

独立に固定した7件を、Cloud の単一 build から通常 CLI で各1回 CHECK。指定候補 `d3f2fcea4290693b91be6891c29ecd4879a8c96a`／tree `727e42e8276e459bb00416fdfcd28af6fab56d1e` と比較 compiler `3452a83fee2679057ff1c5366d1f7026cee774f2`／tree `b6bb3c7b254ef9e05adb9c1926fb4a25102b544a` に限定した。

| 固定 case | CHECK 初回 | 固定 oracle に対する判定 |
| --- | --- | --- |
| 01 route ＋ | 3 · `USIZE-EQUALITY-SOURCE-PRECISION` | 最初の NONPASS。direct call の結果を照合する等値式で安全に拒否。入れ子 Copy 値 37／61／19 は未観測。 |
| 02 wrong guard − | 3 · `USIZE-DIVISION-NONZERO` | 期待どおり。実 call 位置で divisor の非ゼロ証明不足を診断。 |
| 03 lane share ＋ | 3 · `USIZE-EQUALITY-SOURCE-PRECISION` | 等値式の実装範囲で安全に拒否。別束縛の guard と 4／0／0 の値は未観測。 |
| 04 meter ＋ | 3 · `USIZE-EQUALITY-SOURCE-PRECISION` | 更新後の `updated@level` の等値式で安全に拒否。nested loan、old／current、終了経路は未観測。 |
| 05 escaped loan − | 3 · `USIZE-EQUALITY-TYPE` | 呼出し側の `u8` flag 比較で先に拒否。予定した loan result の scope 違反は未検証。 |
| 06 pulse ＋ | 3 · `P5-EXPECTED-EXPRESSION` | 呼出し側の `m8(247)` で安全に拒否。明示 carry と 27／8 の値は未観測。 |
| 07 read-only update − | 3 · `P3-TYPE-MISMATCH` | 期待した操作位置。 `replace` の第1実引数 `copied_view` に型拒否。 |

FIRST は一部で `u8 == u8` を使った。§5.2 は `usize` 比較を明記し、§34.7 は値の比較事実を説明する。固定 source についてこの表は直接の拒否位置を記録し、型の適格性が曖昧な比較を含む行を根拠に対象機能の欠落を断定しない。01 が見せたのは等値式が平坦な式に限られるという拒否で、実行結果の不一致は観測していない。

**到達範囲**　全件 CHECK exit 3・stdout 0 bytes。正例 4 件は予定の次層へ進めず、負例 2 件は予定した義務の位置で拒否、05 は予定義務まで未到達。C17 発行、strict C17、O0/O2 native、実値／実状態照合は全件未実行。したがって C17 層の未対応や wrong-code を判定する観測は無い。Evidence branch の独立復元検証は別途 receipt を追記する。

[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2259#issuecomment-7696146509) · [FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2259#issuecomment-7696159014) · [First NONPASS](https://github.com/wakairo/NewLang_Compiler/issues/2259#issuecomment-7696241443) · [Raw CHECK reports](https://github.com/wakairo/NewLang_Compiler/issues/2259#issuecomment-7696297674)