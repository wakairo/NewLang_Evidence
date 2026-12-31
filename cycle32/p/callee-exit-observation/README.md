# 第32回 Pの別関数を越える所有者選択の観測

#2660の固定候補 `b51abef678038a5425225b9af8ea62fb36c1c83d` を基点に、別枝 `9e943e6b0ad554d7197488aef189a1c03c598078`（tree `187f662538bec22613940b4e3dee9c171b42a09e`）でCHECK内部を観測した。受理・拒否又はloweringを変える候補ではない。 [観測差分](callee-exit-observer.patch) · [正本の公開原本](https://github.com/wakairo/NewLang_Evidence/tree/acbe556e92a86a170172242c49b6c2cc7a7bcfcc/advisor-probes/compiler-e3295614)

正本calleeのtail IFについて、検査済みの各腕のworldと実結果をそれぞれcloneし、通常と同じ `end_bindings` と `nl_sem_function_exit` を実行する。返った実root・Allocation・Domainを照合し、反対側でその元が終了したことを確かめる。共通frameの比較時にだけ、各結果が運ぶ責務を比較用cloneから射影する。公開する検査worldや実結果は変更しない。

| 例 | 正常出口の観測 | 通常CHECK / C17 |
| --- | --- | --- |
| s5の実call | 旧元11/24、両方scope終了、各他方の元が終了、射影後のframe一致。CHECK時4、C17時6の実call観測で一致。 | 0 / 3 P13 |
| d4の関数定義の検査 | 既存producerから渡った元9/22について両scope終了・各他方の終了・frame一致。symbolic formalだけの組では現行の絶対元照合ではoriginalとならない。 | 3 P13 / 3 P13 |
| 明文Deferred e3 | scopeは両方終了するが、腕の中のproducerが作った側を既存の元に結べず、paired frame比較まで到達しない。 | 3 CUSTODY-RETURN-ORIGIN / 3 CUSTODY-RETURN-ORIGIN |

[s5 CHECK](s5_loop_helper_choice.check.log) · [s5 C17](s5_loop_helper_choice.c17.log) · [d4 CHECK](d4_loop_choice_via_helper.check.log) · [d4 C17](d4_loop_choice_via_helper.c17.log) · [e3](e3-watch-g.log)

GCC 14.2 Release frontendで観測差分をビルドし、`NEWLANG_P2657_EXIT_OBSERVE=ch newlangc --check 原本` と `NEWLANG_P2657_EXIT_OBSERVE=ch newlangc --emit-c17-to 出力.c 原本` を実行した。e3だけは `NEWLANG_P2657_EXIT_OBSERVE=g`。出力中の `actual=0` はownerがない実タグの観測。`original=1` は元が照合できた場合又はその腕に所有責務がない場合。定義のモデルworldの整数や同じIDを、実callに跨る権限には使えない。

## 次に変更する単位

1. `source_if` の会合点で、正本arm、実結果、退出済みworldと正常出口を組にする。全formalの退出とloan終了は各armで通常の関数境界を通す。定義段階ではformal位置の条件から始め、実callでordered actualsへ対応する。
2. `body_result`、`call_body` とHのBODY封印は現実装では単一のworldに属する具体的な結果IDを前提とする。結果IDの片方を代表にせず、実caller/calleeと二つの正常出口を結ぶCHECK発行の証拠を追加する。caller側の最初の通常terminalは、二つの検査済みpost-worldごとに照合し、正常消費後の共通frameへ戻る。
3. `copy_call_invocation` は単一BODYと親のworldの同一性、`copy_call_value` は実ownerの具体的なpackageを要求する。正本calleeは実行時に一回呼び、実際に返った値をcallerのterminalへ一回だけ渡す。calleeとterminalを別のworldの実値で組み立てたり、terminalをcallee内へ移してloan終了を早めたりしない。共通の生成BODYを両証拠で確認できない場合は、引き続きC17を拒否する。

二つの出口の局所的な成立を観測した段階。新しい結果証拠の発行・合流・C17の受入れは未実装。 [Mの独立設計レビュー](https://github.com/wakairo/NewLang_Evidence/blob/26329a7cf798796f1bde2c7a79e1932edfc4860a/cycle32_m/SUMMARY.md#2660の実装レビュー選択するヘルパーと端末を別の関数で呼ぶ場合)
