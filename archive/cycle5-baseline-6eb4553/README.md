# 5回目のサイクルの基線（Track C）

main `6eb45536020b3d93cd18de361227b57c2a517622` をGCC 14.2.0でRelease build（frontendだけ）して測った。

- `gen.py`：同じ意味で、確保の個数、Domainの分け方（shared／separate）、解放の順（lifo／fifo）、置き場所（直接／helper、loopの0・1・3回）だけを変えた正例。nativeまで通ったものは、確保を「n回目だけ」「n回目以降すべて」失敗させ、確保と解放の数を照合する（O0、O2）。結果は `pos-results.txt` （65件中17件がnative）。
- `neg.py`：漏れ、二重解放、終わった参照、Domainの早すぎる終了、別のDomain。直接書く形とhelper。最後の `pos-*-param` は、回数を引数で渡す正例（CHECKとC17の出力まで）。結果は `neg-results.txt` 。
- `array/`：loopの外で、分からない添字の配列要素を書く関数。結果は `array-results.txt` 。
- 独立Rの原本ではない。
