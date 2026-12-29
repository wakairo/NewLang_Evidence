# 第24回ループ Track F 独立審査

**採用可。** 同じ実ownerを一つの通常ループで組み直し、独立Copy引数とともに運ぶ #2634 の実装範囲に適用する。Breakがない形の既存制約は下に示す。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8182756835) · [台帳追記](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8182948863)

| 固定対象 | commit | tree |
|---|---|---|
| 基線 | `a7d6f11abb83f458a0806242932b3217d4a47478` | `a8bbd7effde4d5082b8dd3b602319426a3ecf2b0` |
| 生産差分審査 | `7a11122e321a6ed8373ad5b79b982cbb5d1f960c` | `861bccd6e8197e08a99f7b7752fb24f8f2f7790d` |
| 台帳を追加した現行HEAD | `74f20dedfe5d509eaeb530d7e25834e04cced3ff` | `89b64c8cf0451df408c07c654a4be45fe4445ec4` |

現行HEADは審査版の直接の子。差は `ci/minimum/corpus.tsv` に6行追加のみと照合した。固定審査版のバイナリを使い、現行HEADの台帳と全追跡入力3,023本の終了コード・先頭診断を照合した。基線台帳は3,017本。固定審査版をその版自身の台帳で検査すると、追加6入力の未登録で停止する。

## 仕様・実装

[Pank Minus 0.7](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/docs/reference/NewLang_v0_spec.md) と [errata](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/docs/reference/NewLang_Minus_0_7_Errata.md) の §§16.3.7、18.1a、24.1b、27.3、27.5–9、28.1、34.9 を固定。両版の正本は同一。Development Process §4.2 の履歴照合では実backingとDomain、全体move、rawの経路ごとの初期化規則をKEEP、一般化は既存の境界を維持。

- [実root照合](https://github.com/wakairo/NewLang_Compiler/blob/7a11122e321a6ed8373ad5b79b982cbb5d1f960c/src/control.c#L1097) は元と先のlive root、実incarnation、独立配置の領域・offset・長さ、実Allocationとそのbacking、支配Domain、ptrの参照事実・scope／occurrenceを照合する。実AllocationとDomainのmember IDを保持する。Copyとして取り直すptrも同じ参照事実を要する。実元の違う領域・Domainを型から作り直す経路は見つからなかった。
- [各Continueの閉包](https://github.com/wakairo/NewLang_Compiler/blob/7a11122e321a6ed8373ad5b79b982cbb5d1f960c/src/control.c#L1425) は組み直したindexを許した後も各Copyスロットの `package_includes` を通し、`changed_loop_frame` の比較と `nl_raw_includes` を要求する。独立例はownerを二つのCopy引数の間に置き、両Continueから異なるCopy値を運んで、二周目以降と実際の終了を確認した。後の周の独立Copyの加算は `USIZE-ADDITION-PRECISION`、別Domainは `P14-LOOP-CARRY`、捕捉した外側のaffine availabilityの変更は `P14-CONTINUE-AVAILABILITY`。
- [Breakの共通合流](https://github.com/wakairo/NewLang_Compiler/blob/7a11122e321a6ed8373ad5b79b982cbb5d1f960c/src/semantic_check.c#L16876) は全normal Breakで実ownerと外側frameを検査し、`join_copy_changes` から `nl_raw_join` を通してから結果を移す。固定raw例の二つのBreakでは既存17、共通99、その腕の52／143を実際に読んだ。片側だけの未初期化は退出後の読取りで `P4-UNSPECIFIED-READ`。Returnの腕は外側関数に流れ、normal Breakのraw合流に加わらない。実rootからの読取りは61、BreakのCopy値は81／92、Returnは153。消費を省いたReturnは `P5-SCOPE-OBLIGATION`。正例で実ptrの破壊、Domainの終了、対応Allocationの解放を行い、確保失敗を三つの呼出し位置にそれぞれ注入した。
- 明示終端を欠く負例は普通のCopy対照で `P14-BODY-FALLTHROUGH`、ownerを組み直す対照でより早い `P14-LOOP-PRECISION` を記録した。

## 対照結果

GCC 14.2.0 / CMake 3.31.10 / Debian 13 x86-64 / Release frontend-only。正例nativeはGCC `-std=c17 -pedantic-errors` の O0/O2。拒否した生成は、既存出力の同じinode・時刻・内容と未作成出力の状態を確認した。

- 独立固定9本は基線の両入口で9拒否、候補は2受理・7拒否。実rootとraw合流の正例は通常16/16・ASan＋UBSan 16/16でassert、確保失敗、対応する解放が一致。
- #2630の固定27本と #2628 の固定20本では、既存の受理からの後退と予期しない目的診断の変更はゼロ。#2630の `m-two-slots` だけ候補の両入口で新たに受理。GCC O0/O2で、Continueなしの7とContinueありの42が一致した。#2630のraw5本は両版4受理・1拒否、各版native20/20、候補はASan＋UBSanも20/20。#2628は両版11受理・9拒否、各版native40/40。
- M・公開助言の17本は基線5受理・12拒否から候補7受理・10拒否。新たな2本は独立カウンタと実rootの組み直しで、両入口とGCC O0/O2で合格。実行しない想定の発散対照 `real_owner_keep` は両版のCHECK/C17が受理した。固定候補の恒久試験14本は6正例・8負例で期待に一致。
- S30原本は SHA-256 `b666ea30e871eb9e10e7ebf320f11eac6eb5981c5a38b04bdef8cbf11595498a`。両版で両入口とnative O0/O2を通過し、assertと実確保／解放3/3。監査入口は両版とも72行目 `USIZE-ADDITION-PRECISION`、`wrong` 0で算術・探索の未解消が残る。
- §27.8のBreakなしの境界も確認した。ownerを組み直してContinueだけを繰り返す対照は、基線のCHECK/C17終了3から、候補でCHECK終了0／C17終了4 `V1-BACKEND-UNSUPPORTED` へ変わった。無改変ownerとCopyだけの発散対照も、基線と候補の両方がCHECK終了0／C17終了4。同じownerを一スロットで組み直し、終了時に閉じて関数のReturnだけで抜ける有限例は、両版とも `P14-ZERO-NORMAL-RETURN-PRECISION`。無改変owner＋CopyスロットのReturnのみも同じで、Copyのみの有限Returnは両版でC17と実行が通った。既存のzero-normal境界を解消した採用判断ではない。

## 未確認と継続範囲

一般の別owner循環・複数owner積／直和、nested production、HeapArrayのループ引数、§18.1c のHolding経路は #2634 の一般化に含めない。公開比較では既存の止まり方を記録した。Clang・全CTest・コンパイラ自身の故障注入・#2628の別coverage計装は再走していない。全投入に対する検証済み同値性の主張はしない。

初回固定は `f9c5de8efb628ff598ee2cb498b2c35444600e3b`、Breakなしの境界は `55bd09eee64245754d3519443dcfeb728ed81058` と `29316b4ff196c33eea65beaf3cddad9b9531ab0f`。最初の一スロット入力が古い引数を残してarityで拒否されたため修正対照を別固定した。確保traceを生じないCopy対照はtraceを外して同一入力で再実行した。発散対照を一度nativeに渡した観測はtimeoutとして保存し、CHECK・C17だけで再走した。
