## Track / scope

Track: P
Issue: #2670 （2つ目。1つ目の配列の長さは [PR 2672](https://github.com/wakairo/NewLang_Compiler/pull/2672) ）
Canonical authority: #2670 の[Cの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2670#issuecomment-8272387744)
Change summary and stop condition: くり返しの先頭で「前の中身のまま」と仮定した場所を、どの `continue` もそのまま残すかを確かめる。誤受理が1件でも出たら止める。

**独立Rは、このPRを読まないでください。**

## 何が起きていたか

くり返しの外の変数へ、いま入っている値と同じ値を書き戻すと、次の周は「くり返しの前の中身のまま」から始まります。くり返しを閉じる判定は、値の範囲だけを比べ、この仮定が守られたかを比べませんでした。変数を1つずつずらすと、2周以上たって別の値が届くのに、 `p <= q` などの前の事実を使い続けます。 `bool` でも、1つの数でも起きます。詳しくは[原因と直し方](https://github.com/wakairo/NewLang_Compiler/issues/2670#issuecomment-8272381639) 。

## 直し方

- 閉じる判定に1つ足しました（ `keeps_contents` ）。残さない場所は「分からない値」にして、本体をもう一度検査します。型は見ません。 `struct` と配列は、部品ごとに見ます。
- 場所が1つ外れるだけの回は、「8回で範囲の事実を捨てる」の回数に数えません。数えると、ずらす鎖が長い時だけ、関係の無い正しい事実を失います。1回に少なくとも1つ外れるので、必ず終わります。

## 確かめたこと（PR 2672 の上）

| 確かめ | 結果 |
| --- | --- |
| Tの `late.py` （ `81a3d706` ） | 誤りの受理は52本から0。失う正しい対照は0。受理した327本の生成Cは全部正しく動く |
| Tの集合 43,269本 | 開始時のmain `a674fc06` と、判定、診断、行の違い0。時間0.98倍 |
| 乱数 10,000本（答えは別に実行して決める） | 誤りの受理0。同じ作りの4,000本で、直す前は17本 |
| ASanのコンパイラ | 新しい試験と、乱数400本で問題なし |
| 新しい試験 `tests/p2670/same_contents.py` （122本、ASanで6秒） | 成功。直しを外すと43本が落ちる |
| 手元の GCC 14 Debug のCTest | 関係する344件が全部成功。全件はCIに任せます |

## 正しいのに、新しく断る物

乱数4,000本で30本ありました。崩れた仮定で、たまたま通っていた物です。[代表の2本と書き方](https://github.com/wakairo/NewLang_Compiler/issues/2670#issuecomment-8272560684) ：

- 別の値を置いてから、元の値へ戻す形。
- 遅れて別の値が届くが、それも条件を満たす形。

使う前に `assert(x0 <= q);` のように書くか、変数を外に置かずにくり返しの引数で渡せば通ります。

## 分かっている限り

- 関数の引数の値を入れた直和と配列は、正しい対照も今のmainで断られます。そのため、この2つでは「失わない」ことまでは確かめられていません。
- ずらす鎖がN個なら、本体をN回ほど検査し直します。60個で最大0.8秒です。

## Historical design audit (§4.2)

Historical design audit: N/A。検査の誤りの直しで、仕様の選択は変えないため。

## Validation / review

- Running implementation: 上の「確かめたこと」。Cの生成も動かした。
- Use through a function summary / without a body: Tの表で、関数と `ref` 越しに替える形を見た。

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_014VLHC17ALXxuxJurdXyMpf
