# 第27回開始版の本体非参照の再測定

Compilerは `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`、tree `02e6e31ea512f666b2e17df03bad03e519205e39`。第24〜25回と同じ公開550入力をSHA-256で全件照合。GCC 14.2のRelease frontend-onlyで、普通のCLIと、定義を検査するときに呼出し先の本体を開かない対照を追加する観測器を比較した。観測器は固定の第24回パッチをそのまま適用し、定義を観測した後に通常の検査を最後まで実行する。 [以前の入力と測定仕様](https://github.com/wakairo/NewLang_Evidence/tree/21a5384f0f6f77146ab573cf5ac21be743325583/cycle24/track-p/measurement) · [第25回の追試](https://github.com/wakairo/NewLang_Evidence/tree/b234d295c847cedd328a098dd672892096c8ba33/cycle25/c-owner-summary)

普通の検査は421受理・129拒否。生のCLIと観測器の終了値または先頭診断の差は0。本体なしの試行で全定義が足りたのは **411/421本（97.6%）**、残り10本には本体が必要な30観測があり、ファイルと定義名の組で数えると24定義。測定不能による除外は0。定義に入る前に呼出しが特殊化されて観測不能な場合は、受理に加算しない。 [集計](summary.tsv) · [不足個票](needs-body.tsv) · [入力の固定manifest](historical-inputs.tsv)

観測器の最初のsparse checkoutでは、CTestを無効にしてもトップレベルCMakeが読む12個のCMake断片がなかった。固定sourceから断片を復元し、同じRelease設定で成功した。再現時に完全なcheckoutを使うか、`configure-first.log` の断片も含める。これは本体参照の測定値であり、任意の契約の生成能力や分割コンパイルの合格を表すものではない。
