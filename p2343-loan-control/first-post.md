## P FIRST · 編集前の判別結果

保護 main `2b76722` / Minus 0.7 の無変更 GCC Release frontend-only。自作正例と既存拒否対照の source、oracle、初回 stdout/stderr/exit を固定しました。原本は R から独立です。

| 対照 | 無変更 main | 期待する結果 |
|---|---|---|
| `usize(u8)`、`usize/u32` の引数上限 loop を貸出外と IF 内で比較 | 6/6 CHECK・C17・strict GCC O0/O2 native | 拡幅 255 と 37、loop 0 と n、IF 偽腕の別値 |
| 同じ拡幅を固定 Array の read/write loan 内 | CHECK `P3-UNKNOWN-CALLEE`、C17 0 B | 解決済みの core 型に同じ u8 値を渡す |
| 引数上限と同じ span の `len` 上限を read/write loan 内で比較 | usize 4件は加算の `USIZE-ADDITION-PRECISION`。u32 4件は `P14-LOOP-PRECISION`。C17 0 B | fresh carry が進み、通常 exit の値は引数又は extent |
| 変換を含めない直接 call、loan 内／loan 結果後、実要素の read 結果を引数 | 5/5 CHECK・C17・strict GCC O0/O2 native、19 又は 73。未登録の別 call は P3 | 実際に登録した関数と評価済みの Copy、loan exit を保持 |
| `usize(u8)` を含む helper と Array を同じ unit に置く、又は loan の正常結果後に外側 loop | CHECK P3 は scanner 呼出しより前の変換位置から始まる | 同じ値変換を登録済み helper と外側の carry でも利用 |
| `i < len(view)` の同じ添字で読む走査 | CHECK は先に Continue の `+` で停止、C17 0 B | 開始0→(2,73)、終端4→(4,0)、末尾から未発見→(4,0)、開始5→(5,0) |

代表 `widen-read` 415 B `d3125480…`、`loop-read-usize-extent` 375 B `ca81c1cb…`、走査 1,501 B `fd62129d…`。既存の escape、read-mode の書込み、別添字は各指定診断を維持。新しい fall-through と不適格変換は基点では先行停止があるため、その負例の目的診断は修復後に確認します。全36 source と初回 raw を保全しました。

変更する責務は、値変換が貸出や無関係な宣言で普通の資格を失う箇所と、同じ単一 loop のヘッダ・到達辺・正常 exit が貸出の内側で再利用されない箇所です。既存の loan 発行／退出、範囲証拠、live scope、C17 の実参照と実引数を維持します。独立 `g9e` の P3 がこのどれに由来するかは未判定です。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2343) · [独立性と loan 外退出に関する補足](https://github.com/wakairo/NewLang_Compiler/issues/2343#issuecomment-7865612693)
