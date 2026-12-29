# 第22回 Track F 局所 ptr スロットと固定対照

対象 `9ffe9e0f87f94a2bcde508070204bd481ef2001e`（tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`）。基線 `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`（tree `f8bd437951551cc14740572808b235bf7a529897`）。Linux x86-64、GCC 14.2.0 Release frontend-only。両実行ファイルの SHA-256 は `sha-base.txt` と `sha-candidate.txt` に記録した。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8174408628) · [CURRENT_SPEC](https://github.com/wakairo/NewLang_Compiler/blob/fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79/docs/reference/CURRENT_SPEC.md) · [0.7 errata](https://github.com/wakairo/NewLang_Compiler/blob/fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79/docs/reference/NewLang_Minus_0_7_Errata.md)

## スロットと参照先

スロットの貸出は字句ローカルの独立した place に限定する。stand-in、集約の子、sum の子、Domain や backing のある場所をこの入口で認めず、ポインタ型を検査する。値の置換はスロットの incarnation を保ち、実際に取り除いた旧値を返す。CHECK は読取り時のポインタ package を `copied_from` に記録する。生成側の `copy_call_written_pointer_slot` は、宣言側と使用側の同じスロット incarnation、書込みの証拠、分岐由来の値の所属を照合する。参照先の再貸出には別に、読取り mode、実際の参照先の place／incarnation と有効な scope が必要になる。 [スロットの選択](https://github.com/wakairo/NewLang_Compiler/blob/9ffe9e0f87f94a2bcde508070204bd481ef2001e/src/ordinary_control_internal.h#L43-L51) · [使用点の照合](https://github.com/wakairo/NewLang_Compiler/blob/9ffe9e0f87f94a2bcde508070204bd481ef2001e/src/c17_copy_call_internal.h#L924-L937) · [参照先の照合](https://github.com/wakairo/NewLang_Compiler/blob/9ffe9e0f87f94a2bcde508070204bd481ef2001e/src/c17_copy_call_internal.h#L3494-L3522)

`inspect-slots.log` は同じスロット7／incarnation 7で、置換旧値と現在の参照先が root 1、2、2、1 と変わることを示す。各再貸出はその read scope に属し、GCC の厳格 C17 `-O0/-O2` の値は41、199、199、41。元の Domain と確保成功・失敗の経路も実行した。別 Domain の read は `ALLOCATED-DOMAIN-MISMATCH`、スロットへの ref の持出しは `P8-EXIT-DEPENDENCY`、スロットのポインタ化は `P3-POINTER-SLOT-POINTER-PROFILE` で、それぞれ CHECK と通常C生成が止まった。

最初の `borrowed-slot-read` は、非排他的な `loan_write` 中の Copy を拒否すると誤って予想した。その操作で `replace` に渡す値は旧参照先のままであり、誤って199とした assert も41に訂正した。初回条件・合否・生成 C は保存した。訂正後の同じ操作は厳格 C17 の両最適化で41を観測した。 [基線の§§11.2、13.8](https://github.com/wakairo/NewLang_Compiler/blob/fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79/docs/reference/NewLang_v0_spec.md#L1763-L1800)

## その他の固定対照

- 事前固定16例の両入口は正例8受理、負例8拒否。重ねた直接呼出し、短絡、値の singleton と非singleton、書込みの実対象による事実の失効、同じ owner・Domain、正常と確保失敗の解放を確認した。候補で元の22実行がすべて一致。
- 公開R40は全40行で入力digest、両入口の合否・終了状態・先頭診断が基線の台帳と一致。正例19本のassertと確保／解放数が合う。V07は行435 `P3-RESOURCE-LIMIT`、B19は行496 `FIELD-STALE-BASE`、S30は `USIZE-ADDITION-PRECISION`。B19は既存のC出力と未作成パスを保全した。
- `.len` の負例では同じ `SOURCE-DOT-RESERVED` が `value@len` と `len(span)` の用途を明示し、単一の置換案は出さなかった。正しい `len(span)` は両版で受理し、Cから長さ3を観測した。
- #2611 の旧 `b82b021c` は `UNENTERED-ARM` を出した。基点と固定候補は初回 break で0と5の入力のどちらにも1を返し、注意は出ない。到達する continue 対照は `USIZE-DIVISION-NONZERO`。注意の未解消と実行上の非評価は両版で同じ。`fixed/loop` の生成Cでは初期キャリー0の比較から `break` に達し、後続の除算を迂回する。 [旧版を含む固定観測](https://github.com/wakairo/NewLang_Evidence/tree/2d47d17942d0ea7bcf2a160f90952cfb84faf821/cycle22-f/preparation)
- `--audit-summaries` は固定と追加20本で基線41、候補42の比較、`answered` は双方3、wrong／denied は0。局所スロットの2対照では `an effect has no name`、Domain を使う呼出しでは `takes a LifetimeDomain` を `unused` に記録した。比較から除外された呼出しの一般保証は未確認。

## 公開集合と資源

- Fの公開20,389本は、両入口の合否、終了コードと先頭診断の差が0。通常C17の成功4,860本は生成CのSHA-256も全件一致。上限の拒否は両版とも各入口2件。全件の交互測定ではCPU、wall、最大RSSに世代間の後退を観測しなかった。
- Tの公開43,269本は、固定集合41,357・正常120・真正負例集合120・編集途中1,420・上限252。上限の中の真正負例も含め134/134本を両入口で拒否。合否、終了コード、先頭診断、C生成物の有無の変化はいずれも0。CHECKのみ通る506行は基線の既存差と全件一致。編集途中は453／238を受理。Rの非公開原本とモデルの非公開途中版は分母外。
- Tの資源の初回比較はCPU閾値超がCHECK 4件、通常C 11件。その近傍33件を加えた全48件を同じ入力・両バイナリで各3回交互測定し、CPU中央値・最大RSS超過と診断の差はすべて0。候補CPU 0.5秒以上での最大CPU比はR18の `L06` のCHECKで1.185倍（1.354→1.604秒）。編集途中の `r19-L06-309-37` の通常Cは初回0.542→0.722秒、最終交互測定0.428→0.412秒。初回と両方の再測定を保全した。
- V07の公開assertと確保・解放18／18は資源上限のため未到達。G07の実確保・解放は14／14。B19は目的拒否、S30は既知の精度境界のまま。G07、V07、B19、S30の各3回の交互測定で、CPUと最大RSSの1.2倍超の増加はなかった。

再生成・個別比較は [metrics/README.md](metrics/README.md)、CPU／wallと最大RSSの集計は [公開集合](metrics/public-table.md) と [公開原本](metrics/focus-table.md)、時間の閾値近傍は [再測定](metrics/recheck-final/summary.json)。Clangでの全件、全件CTest、公開集合全件のnative実行と、要約監査で除外された呼出しの一般保証は今回の確認範囲外。
