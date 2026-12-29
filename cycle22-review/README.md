# 第22回 Track F 局所 ptr スロットと固定対照

対象 `9ffe9e0f87f94a2bcde508070204bd481ef2001e`（tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`）。基線 `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`（tree `f8bd437951551cc14740572808b235bf7a529897`）。Linux x86-64、GCC 14.2.0 Release frontend-only。両実行ファイルの SHA-256 は `sha-base.txt` と `sha-candidate.txt` に記録した。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8174408628)

## スロットと参照先

スロットの貸出は字句ローカルの独立した place に限定する。stand-in、集約の子、sum の子、Domain や backing のある場所をこの入口で認めず、ポインタ型を検査する。値の置換はスロットの incarnation を保ち、実際に取り除いた旧値を返す。CHECK は読取り時のポインタ package を `copied_from` に記録する。生成側の `copy_call_written_pointer_slot` は、宣言側と使用側の同じスロット incarnation、書込みの証拠、分岐由来の値の所属を照合する。参照先の再貸出には別に、読取り mode、実際の参照先の place／incarnation と有効な scope が必要になる。 [スロットの選択](https://github.com/wakairo/NewLang_Compiler/blob/9ffe9e0f87f94a2bcde508070204bd481ef2001e/src/ordinary_control_internal.h#L43-L51) · [使用点の照合](https://github.com/wakairo/NewLang_Compiler/blob/9ffe9e0f87f94a2bcde508070204bd481ef2001e/src/c17_copy_call_internal.h#L924-L937) · [参照先の照合](https://github.com/wakairo/NewLang_Compiler/blob/9ffe9e0f87f94a2bcde508070204bd481ef2001e/src/c17_copy_call_internal.h#L3494-L3522)

`inspect-slots.log` は同じスロット7／incarnation 7で、置換旧値と現在の参照先が root 1、2、2、1 と変わることを示す。各再貸出はその read scope に属し、GCC の厳格 C17 `-O0/-O2` の値は41、199、199、41。元の Domain と確保成功・失敗の経路も実行した。別 Domain の read は `ALLOCATED-DOMAIN-MISMATCH`、スロットへの ref の持出しは `P8-EXIT-DEPENDENCY`、スロットのポインタ化は `P3-POINTER-SLOT-POINTER-PROFILE` で、それぞれ CHECK と通常C生成が止まった。

最初の `borrowed-slot-read` は、非排他的な `loan_write` 中の Copy を拒否すると誤って予想した。その操作で `replace` に渡す値は旧参照先のままであり、誤って199とした assert も41に訂正した。初回条件・合否・生成 C は保存した。訂正後の同じ操作は厳格 C17 の両最適化で41を観測した。 [基線の§§11.2、13.8](https://github.com/wakairo/NewLang_Compiler/blob/fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79/docs/reference/NewLang_v0_spec.md#L1763-L1800)

## その他の固定対照

- 事前固定16例の両入口は正例8受理、負例8拒否。重ねた直接呼出し、短絡、値の singleton と非singleton、書込みの実対象による事実の失効、同じ owner・Domain、正常と確保失敗の解放を確認した。候補で元の22実行がすべて一致。
- 公開R40は全40行で入力digest、両入口の合否・終了状態・先頭診断が基線の台帳と一致。正例19本のassertと確保／解放数が合う。V07は行435 `P3-RESOURCE-LIMIT`、B19は行496 `FIELD-STALE-BASE`、S30は `USIZE-ADDITION-PRECISION`。B19は既存のC出力と未作成パスを保全した。
- `.len` の負例では同じ `SOURCE-DOT-RESERVED` が `value@len` と `len(span)` の用途を明示し、単一の置換案は出さなかった。正しい `len(span)` は両版で受理し、Cから長さ3を観測した。
- #2611 の旧 `b82b021c` は `UNENTERED-ARM` を出した。基点と固定候補は初回 break で0と5の入力のどちらにも1を返し、注意は出ない。到達する continue 対照は `USIZE-DIVISION-NONZERO`。注意の未解消と、実行上の非評価は両版で同じ。 [旧版を含む固定観測](https://github.com/wakairo/NewLang_Evidence/tree/2d47d17942d0ea7bcf2a160f90952cfb84faf821/cycle22-f/preparation)
- `--audit-summaries` は固定と追加20本で候補に42比較、wrong／denied は0。局所スロットの2対照では `an effect has no name`、Domain を使う呼出しでは `takes a LifetimeDomain` を `unused` に記録した。比較から除外された呼出しの一般保証は未確認。
