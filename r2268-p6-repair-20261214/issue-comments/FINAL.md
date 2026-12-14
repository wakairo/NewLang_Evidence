## R FINAL — P6 repair head の独立校正

対象は公開 head `42be234568e36740d4bb4e485976f1cd233be7cf`／tree `c220b3b9a513c0e8446fba15f107e84a4d99be35`、比較規範は凍結 `spec-minus-0.8`／`e634cdad8b9e307252f7b80fc28ae222804b8112`。独立 Cloud の Release build 1回、固定入力6本。既存 R03 に代えて、別に固定・照合した大小比較を第6入力にした。

| 入力 | 最初の判定と到達層 | 実測 |
| --- | --- | --- |
| 新規 Copy／通常 block | CHECK・named C17・strict C17・native O0/O2 が完了 | 商 `5`、余り `3`、zero arm `0`、observer `0`。両演算に同じ block の結果が届いた。 |
| 新規 Result MATCH | CHECK・named C17・strict C17・native O0/O2 が完了 | `Ok` の商 `4`、余り `10`、zero arm `0`、`Err` payload `71`、observer `0`。実 emitted carrier の構成と MATCH の各選択辺を照合。 |
| 新規 別の値の guard | CHECK と clean named emit が exit 3 | `USIZE-DIVISION-ZERO`。別の非ゼロ値を比較しても実除数は `0`。C17 path なし、stdout 0 bytes。 |
| 新規 正常 predecessor | CHECK と clean named emit が exit 3 | `USIZE-DIVISION-NONZERO` が `%` の位置。片方の正常 incoming edge が無保護。C17 path なし、stdout 0 bytes。 |
| 既存 R01 guard | CHECK・named C17・strict C17・native O0/O2 が完了 | `37 / 61 / 19`、observer `0`。emit 済み C は旧 R01 実測の C17 と byte 一致。 |
| 追補 unsigned 大小比較 | CHECK exit 3 | `usize(0) < width` の腕内、商 `/` 位置で `USIZE-DIVISION-NONZERO`。同じ Copy 除数への非ゼロ事実の証明に未達。後続の余りと C17/native は未実行。 |

実値は原 C17 の unit entry の終了と別に、同じ translation unit の witness で emitted helper と observer から観測した。Result の witness は、その生成単位の実 constructor と同じ初期化を用いた。負例には native を実施していない。今回の成功範囲は最初の4新規対照の規範上の観測と旧 R01 の再校正に限り、unsigned 大小比較由来の入力は安全な未達。Evidence の独立復元 receipt を追記する。

[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703226736) · [FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703238815) · [最初の実値](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703306665) · [追補固定](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703365219) · [追補不達](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703389044) · [raw と SHA-256](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703416462)