Track: C

## 第28回 非公開の所有者直和試験

Mの範囲確定後、Rが新作と期待を先に固定し、基線 `0a4864c9` と修復候補 `acff12aa` に同じ試験を実行した。両版とも正の22入力中16、6系統中4が通常CHECK・名前付きC17・厳格C17とnativeの実測を通過。到達した失敗注入12件は期待通り、予定16件のうち4件はコンパイル時に停止。正例6件の先頭診断は両入口とも `P8-SIGNATURE-PRECISION`。内部エラーと入口間不一致は0。負例は5/5拒否・出力保全、狙った規則まで到達したのは4/5。Deferred 3件、構文除外0。

旧§18.1cの候補 [#2648](https://github.com/wakairo/NewLang_Compiler/pull/2648) の公開修復とは別の適合残件として維持する。公開例から署名の制約箇所を調査し、新しい候補は別の非公開試験で判定する。Rの入力は非公開に保全し、Pへの共有は合否と診断コードまで。事前固定SHA-256 `c6ae826e7a8463c580a137a4b1640941a1a5b8a2d16912a64ae02966dc298aca`。 [Mの公開18組の裁定](https://github.com/wakairo/NewLang_Evidence/blob/9b8037435f46e76c42dfb61a6a8acc29c562afbf/cycle28_m/PUBLIC-SCOPE.tsv) · [Pの公開修復記録](https://github.com/wakairo/NewLang_Evidence/tree/26845585da67a6af0c76ba994b09f7eb7dcdc3f9/cycle28/p-unentered-owner-call)
