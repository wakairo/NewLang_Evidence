## P FIRST · 変更前固定

実 main `01dda912dbed9869ec870ed6fe885ce087ad7642` の無変更 GCC Release frontend を測定。公開提言の5原本を含む29 source と期待を固定しました。manifest SHA-256 `2cbd597771eb453b5f7e0fb3093bd01b87c557f9413ff84dc0dba27bbd278d25`、oracle `56fbd38604b78daa90aad2a3b4a602f86a94f25011d42a729a5602b103cb326c`、初回 raw 集計 `3338a77c65f24f6b0722a891b1da9f8182f72e4489bd357e97712c9e492eb559`。 [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7860473054)

| 対照 | 変更前の最初の層 | 固定期待 |
| --- | --- | --- |
| 提言の `u32` 枝、`u32/u8/i32` loop、`u8→u32` の実上限 | CHECK `INTEGER-ARITHMETIC-PRECISION` | `MAX-1` から `MAX`、0/5・0/255、実 Return 3 と Break 6 |
| `usize` loop、`start <= limit` 後の残量 | CHECK `USIZE-ADDITION-PRECISION`／`USIZE-SUBTRACTION-PRECISION` | 0/5、差 `5`／同境界・範囲外 `0` |
| 逆向き比較と不変 Copy、明示 Return 対照 | CHECK `INTEGER-ARITHMETIC-PRECISION` | `-2` と i32 上端、正常／Return の実値 |
| 別値、偽辺、合流後、実値書換え、`<=`／等号だけの加算、signed 差の overflow | CHECK 3、stdout ゼロ、既存／未作成の名前付き出力を保全 | 拒否と保全 |
| 採用済み P2050 の Array4／別 local への Copy・`array_span` | 既存例 CHECK 0・C17 0。Copy と span は `ARRAY4-FORM-UNSUPPORTED` | 現行対照を維持し、同じ完成値と別配置、実 loan の中で bounds を照合 |
| 0.7 候補の `Array<u8,2>` 値引数／結果、空 Array | `P2-EXPECTED-TYPE`／`ARRAY4-TYPE-PROFILE` が最初 | 採用と実基点照合後、実値203／長さ0・空 span の element 拒否 |

定数比較の公開原本は CLI 入口の main がなく停止し、元定義を同一バイトで保持した実行用 sibling は CHECK→C17→strict GCC O0/O2。実値 `10`／`10`。実値比較では、同じ厳密型の2実値を到達辺上で照合し、厳密比較から型の端を1つ縮めます。同じ対の順序は unsigned 差と実 span の境界に再利用できるかを確認します。後退辺には実 Continue と既存の閉包検査を使います。
