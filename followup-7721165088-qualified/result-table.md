## C RELEASE 7721165088 の追加34件

初回の固定 HEAD は `7ecf9c61`。最終の native 行は SOURCE → CHECK → checked-owned → strict C17 → 実行まで到達しました。実値は結果束縛を検査し、trap は SIGABRT と `NewLang: assertion failed` を照合しています。CHECK 拒否の標準出力は0で、既存出力と未作成の出力先を保全しました。

| 固定入力 ID | 初回 CHECK 3 | 最終の到達層・実値 | §34 の手段または成立理由 |
| --- | --- | --- | --- |
| `u8-copy-bound` | `INTEGER-ARITHMETIC-PRECISION` | native 255 | 同じ x の上限254を Copy へ保持して1を足す。 |
| `u8-bound-trap` | `INTEGER-ARITHMETIC-PRECISION` | native SIGABRT | x=255 は上限を満たさず、加算前に停止。 |
| `u8-weak-bound` | `INTEGER-ARITHMETIC-PRECISION` | CHECK 3 `INTEGER-ARITHMETIC-PRECISION` | 255を許さない上限254を x に示す。 |
| `u8-other-value` | `INTEGER-ARITHMETIC-PRECISION` | CHECK 3 `INTEGER-ARITHMETIC-PRECISION` | 実引数が同じ数でも別の値。other に上限254を示す。 |
| `u8-commuted-addend` | `INTEGER-ARITHMETIC-PRECISION` | native 255 | 既知の加数が左。右の Copy の上限254を使う。 |
| `u8-false-edge` | `INTEGER-ARITHMETIC-PRECISION` | native 255 | x>254 の偽辺で x<=254。 |
| `u8-false-edge-fallback` | `INTEGER-ARITHMETIC-PRECISION` | native 7 | 範囲外の辺は加算せず代替値7。 |
| `u16-bound` | `INTEGER-ARITHMETIC-PRECISION` | native 65535 | x<65531 から x+5 の上限65535。 |
| `usize-bound` | `USIZE-ADDITION-PRECISION` | native 1030 | x<1024 と既知の加数7。上限を Copy に保持。 |
| `i64-upper` | `INTEGER-ARITHMETIC-PRECISION` | native 9223372036854775807 | MAX−1 以下を示して1を足す。 |
| `i64-upper-trap` | `INTEGER-ARITHMETIC-PRECISION` | native SIGABRT | MAX 入力は上限を満たさず加算前に停止。 |
| `i32-lower` | `INTEGER-ARITHMETIC-PRECISION` | native -2147483648 | 負の加数では MIN+1 以上を示す。 |
| `field-expired` | `INTEGER-ARITHMETIC-PRECISION` | CHECK 3 `INTEGER-ARITHMETIC-PRECISION` | 同じ数を書き戻しても version が変わる。現 field で再比較。 |
| `field-reproved` | `INTEGER-ARITHMETIC-PRECISION` | native 255 | 更新後に同じ field を再読出しして上限を保証。 |
| `field-sibling` | `INTEGER-ARITHMETIC-PRECISION` | native 255 | 兄弟 field の更新では元 field の version が保たれる。 |
| `sole-left` | `USIZE-DIVISION-NONZERO` | native 4 | 独立 Bool の真腕だけが正常。その腕の d != 0 で商を証明。 |
| `sole-right` | `USIZE-DIVISION-NONZERO` | native 4 | 独立 Bool の偽腕だけが正常。偽腕で得た同じ d の事実を使う。 |
| `sole-return` | `USIZE-DIVISION-NONZERO` | native 17 | d=0 の入力を Return 腕で処理。除算に入らず17。 |
| `sole-assert-trap` | `USIZE-DIVISION-NONZERO` | native SIGABRT | 正常腕の d=0 では assertion 診断。除算へ進まない。 |
| `sole-wrong-branch` | `USIZE-DIVISION-NONZERO` | CHECK 3 `USIZE-DIVISION-NONZERO` | 退出腕だけの証明は使えない。正常腕か合流直後で d を確認。 |
| `sole-bound-add` | `INTEGER-ARITHMETIC-PRECISION` | native 255 | 単独の正常腕の上限を後続の加算に使う。 |
| `and-reached-bounded` | `INTEGER-ARITHMETIC-PRECISION` | native 254 | x<255 の真辺で右へ。項1→2。 |
| `and-skips-overflow` | `INTEGER-ARITHMETIC-PRECISION` | native SIGABRT | x=255 で左が偽。項1だけで停止。 |
| `and-reaches-false` | `INTEGER-ARITHMETIC-PRECISION` | native SIGABRT | 安全に加算して右は偽。項1→2の後で停止。 |
| `and-possible-overflow` | `INTEGER-ARITHMETIC-PRECISION` | CHECK 3 `INTEGER-ARITHMETIC-PRECISION` | 左の比較を x<255 に絞れば右辺の加算を証明可能。 |
| `or-skips-overflow` | `INTEGER-ARITHMETIC-PRECISION` | native 1 | x=255 で左が真。項1だけで1。 |
| `or-reached-bounded` | `INTEGER-ARITHMETIC-PRECISION` | native 1 | 左の偽辺が x<255 を保証。項1→2。 |
| `or-reached-false` | `INTEGER-ARITHMETIC-PRECISION` | native 0 | 左が偽で右を安全に評価。項1→2で結果0。 |
| `or-possible-overflow` | `INTEGER-ARITHMETIC-PRECISION` | CHECK 3 `INTEGER-ARITHMETIC-PRECISION` | 左を x>=255 にして偽辺だけを加算へ通す。 |
| `or-static-overflow` | `INTEGER-ARITHMETIC-RANGE` | native 254 | 既知の左真で項1だけ。右の i64 加算は未実行。 |
| `and-static-multiply` | `INTEGER-ARITHMETIC-RANGE` | native SIGABRT | 既知の左偽で項1だけ。右の i64 積は未実行。 |
| `or-static-subtract` | `INTEGER-ARITHMETIC-RANGE` | native 254 | 既知の左真で項1だけ。右の i64 差は未実行。 |
| `or-possibly-reached-overflow` | `INTEGER-ARITHMETIC-RANGE` | CHECK 3 `INTEGER-ARITHMETIC-RANGE` | 到達する右辺の MAX+1 を避ける分岐か表現可能な代替値。 |
| `static-type-error` | `INTEGER-OPERAND-TYPE` | CHECK 3 `INTEGER-OPERAND-TYPE` | 短絡されても異型加算は拒否。operand の正確な型をそろえる。 |
