Track: C

## 第29回 #2270 の残る二条件の観測対象

固定判定を維持する。`conflicting_loan` は通常のlocal moveとrelayの両方で、拒否時の元の状態と公開結果の保全を独立Fが確認済み。旧 #2201 の固定12件 `NOT_RUN` は履歴として保持する。 [第28回の判定条件](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8213617282) · [独立結果](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8214380457)

合流後の `foreign_world` は、真正な左右の入力、合流に置く代表値、実際の許可判定の三地点を照合する。腕・履歴の入替え拒否は既に確認した。合流後の許可が代表値だけで決まらない、又は両入力の根拠の照合を実際に使うことが残る。実main `4b8cfdd8` で、`owner_choice_frame` と `nl_h_owner_select` から `binding_use`／`owner_entry` の許可までを対象とする。

| 公開前の経路（固定の4行） | 先に閲覧した検査と、残る省略検出 |
| --- | --- |
| 通常の結果 | `walk_body` が実形式引数と各退出の責務を検査してからBODYに結び付ける。通常relayのcanonical BODYは独立Fが確認。関係の欠落をその経路で検出する独立対照が残る。 |
| 実world付き結果 | `nl_h_custody_seal_result` を経てBODY commit、消費側は `nl_h_custody_result_valid` を照合。Fの `grant_result` 対照は7/7で名前付きC17が拒否し、通常CHECKは受理した。固定のこの経路に省略検出あり。 |
| 早期退出 | `nl_h_custody_merge_arm_exits` と `nl_h_custody_arm_exit_projection` が腕と実world・退出集合を照合。実射影の到達はFが確認し、欠落した射影を検出する独立対照が残る。 |
| 合流後の結果 | 物理的なBODYと実結果は第28回Fが確認。代表値に対して側の異なる許可根拠を共有した場合に、公開前に差を検出する観測が残る。 |

必要な境界を各経路で一つずつ外した試験用対照の検出を、通常入口・C17のどの段階かとともに記録する。この4行と合流後の許可根拠を閉じる条件とし、新しいカテゴリを足さない。 [固定ソース](https://github.com/wakairo/NewLang_Compiler/blob/4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb/src/semantic_check.c#L11486) · [既存の省略対照](https://github.com/wakairo/NewLang_Evidence/blob/8823e93d2e009ce5c4a4df50ecb07847d7b874ae/results/omission.tsv)
