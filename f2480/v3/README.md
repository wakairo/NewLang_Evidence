# F #2480 — 規則の第3版の照合と、証明の骨子

対象は [Mの第3版](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023287101) （2026-12-24 06:21 UTC の追記を含む）。Pankのコンパイラの試験ではない。

- [`PROOF.md`](PROOF.md)：「受理したら約束が保たれる」の証明の骨子。
- `model_v3.py`：第2版の模型に、新しいノードの `別` 、`consume_array` のように繰り返される本文（`each`）、1文ごとの事実の検査（J）を足した。第3版が受理するものより広く受理する（`false` の辺と、関数の中の `loop` を通った集合の事実を残す）。
- `v3_*.txt`：規則を全部入れて2万5千本×3 seed、違反0。`off_*.txt`：規則を1つずつ外した結果。`named_v3.*`：反例8。
- 再現：`python3 model_v3.py --precise --sets-apart --programs 25000 --seed 1`（`--off each_head` など）。

模型に無いもの：貸出の途中の `return` と `break` 、積の中の `ptr` 、2つの `ptr` を返す関数、ローカルの `ptr` への `ref` 越しの書込み、sumと配列の中のリンク、`Replaceable` 、`close` 。
