# 第28回 #2270 の読取り観測

実main `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d`、tree `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4`、GCC 14.2、Release frontend-only。入力は第27回Fの固定原本。 [原本](https://github.com/wakairo/NewLang_Evidence/tree/cf308dd5c1a816a3c616578382ced38900d14921/inputs) · [判定条件](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8213617282)

- localとrelayは両入口で同じ `P3-REF-CONFLICT`。競合判定前と拒否直後で、元placeの可用性、根拠ID・incarnation、packageとメンバー、元root、Allocation/Domain、live loanが一致。貸出し終了後は同じpackageと実元を保ち、元placeが消費された。4条件×2入口で計装有無の診断と名前付きC17出力も一致した。
- `binding_use` の既存 `conflicts(...PLACE_END...)` の前後を読んだ。合流後の代表値から許可判断へ至る全経路は未確認。第27回Fの別履歴対照で確認したのは各腕の対応。
- 選択された実worldの結果は `nl_h_custody_seal_result` が呼出し・子を記録し、成功後に `nl_h_custody_commit`、`nl_h_origin_take_body` へ進む。通常relayは既存Fの観測でcanonical BODYまで、world receiptは0。早期退出は `nl_h_custody_merge_arm_exits`／`nl_h_custody_arm_exit_projection` が腕の来歴と退出集合を照合。全公開経路の到達と省略検出は未完了。

固定SHAから二つのcheckoutを作り、片方で `python3 observe.py CHECKOUT` を実行する。両方を `CC=gcc-14 cmake -S CHECKOUT -B BUILD -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF` と `cmake --build BUILD --target newlangc` で構成・ビルドする。最後に `python3 verify-loans.py BASE_BUILD/newlangc OBSERVER_BUILD/newlangc` を実行する。独立Fが確認できた範囲を #2270 に記録する。

別の読取り観測では、7本×2入口のBODY commit直前を追った。各入口で延べ128件のcommit直前に到達し、そのうち15件で、非symbolicのworld付きsealを要求する分岐を通った。7本とも無計装とCHECK・生成結果が一致した。ここで数えたものは経路への到達であり、各検査が欠けた版を観測器が拒むことや、合流後に参照した根拠の完全性は未確認。読取りを追加する順は `observe.py`、`observe-results.py`。再ビルド後 `compare-results.py BASE_CLI OBSERVER_CLI` で確認する。
