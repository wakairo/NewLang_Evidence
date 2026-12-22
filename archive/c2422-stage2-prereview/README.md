# #2422 ② 事前審査（Track C）

対象は未公開の候補で、tree `89512c24ca9593e078ed835a3e33db93bb6f6fa6`。比較の基点は `c144818db73114b9db928c30da9b2bbaae7cbdc7`（①）。採否は、公開後の固定HEADで改めて行う。

- `hx.py`：乱数プログラムの読み書きを機械的にhelperへ移し、直接記述と比べる。②の候補ではseed 5000〜6499の1,500組すべてで、受理・拒否と診断が一致。①のseed 5000〜5499では、500組のうち341組だけが一致。
- `fuzz.py`：seed 0〜1499。native 1,227、不正162件はすべて拒否、正しいプログラムの拒否111件（主に `SPAN-ELEMENT-BOUNDS`）、C17での停止0件、誤った値0件。1プログラムにつき5入力をnativeで比べる。
- `san2.py`：ASanとUBSanを付けたcompilerで、helper形のseed 0〜399を処理。報告なし。
- `targeted/`：手書きの例。結果は `targeted-stage1.txt` と `targeted-stage2.txt`。
- `pairs-stage*.txt`：固定した組の結果。入力は `archive/cycle2-baseline-7cc4d3f/pairs`。
- `wrap.c`：確保失敗を起こす試験用。`p-heap-w2r` と `q-heap-alias` で、成功と失敗の両方を実行し、漏れなし。

既知の限界：乱数プログラムは確保の失敗を実行しない。write参照の配列を2つ受け取るhelperは、後の引数の配列だけをループで書ける（直接記述で内側の貸出だけ書けるのと同じ）。
- `root-end/`：参照が生きている間にrootを終わらせる例を、helperの呼出しと組み合わせたもの。結果は `root-end-stage2.txt`。呼出し先がDomainを受け取って終了する形は、引数の型の段階で止まるため、目的の検査に届いていない。
