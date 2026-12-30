# 第28回 Track F #2270 の独立観測

固定実main `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d`、tree `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4`。**競合拒否時の移転元は指定の固定対照で確認。合流後の許可根拠と、公開前認証の全経路は保留。** 旧 #2201 の履歴12件は `NOT_RUN` を維持する。 [第28回の判定条件](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8213617282) · [#2648の採否](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8214269666)

## 競合拒否時の移転元

第27回Fの公開元入力を復元し、Cの公開読取り器を独立Cloudで同じ基線に組み込んだ別読取り用ビルドと無変更版を比較。local移転とrelay移転、loan有無、通常CHECKと名前付きC17の4形×2入口を実測。 `binding_use` 内の `conflicts(...PLACE_END...)` 直前・拒否から戻る直前で、元bindingのAvailable、placeとそのincarnation、current/fact、package 13と3要素、実root 6/incarnation 9、Allocation 1、Domain 1、live loanのplace/incarnation/scopeを比較し一致した。貸出し終了後の成功では同じpackageと実元を保持し、元bindingはConsumed、placeは非live、current/factとowner_placeは0。無変更版と診断、生成Cが一致。拒否では通常の登録結果のrollbackとartifact無し、既存・未作成named出力の保全を確認した。 [8測定](results/loans.tsv)

## 合流の代表値

真正な別腕は同じ数値のpackage/result ID 3を持ったが、 `nl_h_custody_normal_if_edge` で自分の腕は1、別腕は0。独立に登録・CHECKした二つの履歴でも同じ数値IDを別履歴から渡すと0。合流後の `forward(selected)` までactual・formal・resultとcanonical BODYを観測した。当該callは `sealed=0 world=0`。許可の決定点が両腕の根拠を保持するか、代表値を根拠から除くかは未観測で、 `foreign_world` の移管分は保留した。

## 公開前認証

Cの公開読取り器を再ビルドし、7対照×2入口のBODY commit直前を観測。各入口128件中15件は非symbolicのworld付きsealを求める条件に到達。無変更版と終了、診断、生成Cが一致した。通常relayと合流後のforwardのcanonical BODYを記録したが、この対象callのworld receiptは0。早期Returnを含む対照では `nl_h_custody_arm_exit_projection` の成功を観測した。

試験専用コピーで `grant_result` に該当するentry result sealだけを省略した。7対照とも通常CHECKは0のまま、名前付きC17は正常版の0から1/`V0-C-EVIDENCE` に変わり、出力を保全した。この省略はC17公開で検出された。普通のCHECKによる検出、通常・world相対・早期退出・合流後の各実callの全公開経路とそれぞれの必要検査の省略検出は確立していない。 [到達表](results/publication.tsv) · [試験専用コピーの比較](results/omission.tsv)

同じ実mainで前回Fの固定18本を再実行。CHECK／名前付きC17で10受理・8拒否、通常C17 O0/O2とASan＋UBSanで各54/54、拒否出力を保全した。LLVM、全CTest、未指定経路は追加測定していない。 [観測器と入力の出所](PROVENANCE.md) · [原ログ](results/raw-logs.tar.gz) · [再現手順](REPLAY.md)
