# 第一報に使う証拠の索引

主張の強さを、測った版と範囲に合わせるための索引。数値はリンク先が原本で、ここは写し。更新したときは、日付と版を足す。

## 1. 値を経由しても、証明済みの範囲を使える

| 項目 | 内容 |
|---|---|
| 初期仮説 | 分岐の直後に人が範囲を書き直すのは、合流で範囲を捨てているから。値と一緒に運べば、追加の `assert` なしで通る |
| 固定した版 | main `e39871c649e3e5f8b8540242664f070107b38fd9` と候補 `7e5c57ce0a742aa0e3bdd24889fd7897c3799520`（merge後のmain `3859d960ae52c118ea0bbae7f399421d8bb8cf05` とtreeが同じ） |
| 原証拠 | 独立R：[固定](https://github.com/wakairo/NewLang_Compiler/issues/2434#issuecomment-7945113326)、[基線](https://github.com/wakairo/NewLang_Compiler/issues/2434#issuecomment-7945146705)、[候補](https://github.com/wakairo/NewLang_Compiler/issues/2434#issuecomment-7948647784)。Cの審査：NewLang_Evidence の branch `archive/cycle3-baseline-20261222` の `archive/cycle3-review-7e5c57c` |
| 結果 | 両側がnativeで一致した対が 0/6 から 6/6。負例の誤受理は 0/5 のまま |
| 判断の変更 | 本線を自己参照型の段階1から、値の範囲の引き継ぎへ入れ替えた（[裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7944948460)） |
| 測っていないこと | 作った例6組での結果で、実在のコードでの頻度ではない。Rは正例の入力がすべて定数だったと断っている。以前からの #2416 の指標は動いていない（7/10、3/5） |

## 2. 件数の増加が、悪化ではなかった（352 から 463）

| 項目 | 内容 |
|---|---|
| 初期仮説 | IFをMATCHに書き換えると止まるプログラムの数は、合流の改善で減る |
| 固定した版 | 1と同じ |
| 原証拠 | [分類（B、351件）](https://github.com/wakairo/NewLang_Compiler/issues/2431#issuecomment-7945430674)、[移動の記録（P、352件から463件）](https://github.com/wakairo/NewLang_Compiler/issues/2430#issuecomment-7948385610)、[到達表](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7949800598) |
| 結果 | 減らず、111件増えた。書き換え前の形が初めて通り、比較の対象に入ったため |
| 判断の変更 | 件数の解消を目標にせず、原因の母集団として使う。以後は、既知の不一致の解消、既知の成功からの退行、新しく比較可能、その中の新しい不一致、の4つに分けて報告する |
| 測っていないこと | BとPの集計は1件違い、差の原因は確かめていない。件数は機械的な書き換えによるもので、利用者が出会う頻度ではない |

## 3. 使い捨ての試作が、実装の順序を変えた

| 項目 | 内容 |
|---|---|
| 初期仮説 | 双方向リストで最も不確かなのは、生成するCでのリンクの表現 |
| 固定した版 | main `e39871c649e3e5f8b8540242664f070107b38fd9` への使い捨てのpatch（採用していない） |
| 原証拠 | [試作の受理。報告は同じIssue](https://github.com/wakairo/NewLang_Compiler/issues/2432#issuecomment-7945366828)、[組み替えの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2429#issuecomment-7949800213) |
| 結果 | 直線の挿入、削除、解放がnativeまで通り、表現の不確かさは解消した。難所は、リンクの合流の検査だと分かった |
| 判断の変更 | 6段階の計画を、上限の撤廃、直線の操作の縦の1本、合流、の3つに組み替えた。合流の安全性条件の調査を先行させている（#2441） |
| 測っていないこと | 試作は到達の実績ではない。採用した版では、`insque`／`remque` は型の宣言で止まったまま。関数境界と、全試験は確かめていない |

## 4. 事前に原因で分けたので、1つの機構の修復で効いた（loopでの更新）

2026-12-23 追加。

| 項目 | 内容 |
|---|---|
| 初期仮説 | 別々に見える未達の多くは、loopの本体が外側の値を更新できないという1つの原因から来る |
| 固定した版 | 前：main `151ddf83937110e6eea45694643f671508b76bc8`。後：候補 `3a7df794c4e9dcbba042d9d2f9eeb08287ba65dc` と `f782274a0f2c6ec60069e75c2302f09d52a6bee6`。merge後のmain `6eb45536020b3d93cd18de361227b57c2a517622` でも同じ結果 |
| 原証拠 | 修復の前の[原因別の分類（B）](https://github.com/wakairo/NewLang_Compiler/issues/2431#issuecomment-7945430674)、[修復の結果（P）](https://github.com/wakairo/NewLang_Compiler/issues/2437#issuecomment-7975042837)。独立R：[固定](https://github.com/wakairo/NewLang_Compiler/issues/2440#issuecomment-7970822882)、[基線](https://github.com/wakairo/NewLang_Compiler/issues/2440#issuecomment-7970896138)、[候補](https://github.com/wakairo/NewLang_Compiler/issues/2440#issuecomment-7977768188)、[mainとGCC 14.2.0での再測定](https://github.com/wakairo/NewLang_Compiler/issues/2448#issuecomment-7981584886)。集計は[到達表](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7980257953) |
| 結果 | 同じ試料99件のうち未達が 86 から 11（P測定）。独立Rの正常系の受理が 1/12 から 11/12、対の一致が 0/6 から 5/6、危険な側だけが止まる組が 1/6 から 5/6。負例の誤受理は 0/6 のまま |
| 判断の変更 | 「危険な側が拒否された」だけでは安全の証拠にしない。安全な側が通って初めて区別と数える。以前は両方が止まっていた |
| 測っていないこと | 試料は作った例で、実在のコードでの頻度ではない。IF→MATCHの片側停止は同じ期間に 463 から 481 へ増えた（通過も 356 から 371）。理由は2と同じ |

不一致は、同じ試料IDで次の4つに分けて報告する。#2440 での当てはめは上の到達表にある。

1. 既知の不一致が解消
2. 既知の成功が退行
3. 新しく比較可能
4. 3のうち、新しい不一致

## 5. どの条件が一致すれば、過去の保証結果を再利用できるか

2026-12-23 追加。同じ問いに、逆向きの2つの事例がある。

| 項目 | GCCの誤最適化 | 同じtreeでのCIの二重実行 |
|---|---|---|
| 初期仮説 | 生成したCが同じなら、確かめた結果はどのGCCでも成り立つ | tree が同じなら、PRで合格した結果をmainでも使える |
| 固定した版 | 生成Cは同じ。GCC 12.3、12.4、13.1〜13.3、14.1 で誤り、11.5、12.5、13.4、13.5、14.2、15.3、16.2 で正しい | 過去のmain 89件 |
| 原証拠 | [Issue](https://github.com/wakairo/NewLang_Compiler/issues/2443)、NewLang_Evidence の branch `claude/project-thread-cbpr6d` の `gcc-pr114207` | [Tの報告](https://github.com/wakairo/NewLang_Compiler/issues/2449#issuecomment-7983518484) |
| 結果 | 仮説は誤り。sourceが同じでも、compilerの版が違えば値が変わった | treeは89件とも同じ。環境まで照合すると、継承できるのは84件、できないのが4件、判定不能が1件 |
| 判断の変更 | 生成Cに回避策を入れず、サポートするGCCを14.2以降と定めた。測定にはGCCの実際の版を必ず添える | 省略はせず、判定だけを試す。終える条件は[先に決めた](https://github.com/wakairo/NewLang_Compiler/issues/2449#issuecomment-7983528539) |
| 測っていないこと | 挙げた版だけの結果。ほかの誤最適化がないとは言えない | 判定は過去のログへの当てはめ。省略してもPRの採否までの時間は縮まない |

共通の答え：source（tree）だけでは足りない。道具の版、設定、検査の集合、実行した環境まで一致し、元の結果までたどれるときに限って再利用できる。

## 設計例：値の事実の一生（#2430）

次に借用や生存の検査を作るときの型として使う。

| 段階 | 値の範囲ではどうしたか |
|---|---|
| 発行 | 式を評価した時点で、その場所で証明できた区間と、0・全ビット1の除外を値に持たせる |
| 受渡し | Copy、struct、sum、引数、戻り値は、同じ事実を保つ |
| 合流 | 届く全ての辺に共通する事実だけを残す。早期Returnの辺は入れない |
| 失効 | 場所ではなく値に付けるので、上書きすると新しい値に置き換わる |
| 後段での照合 | C17側は、CHECKの結論を信じず、値の事実から演算の前提をもう一度確かめる |

生存や権限にそのまま写せるとは限らない。範囲は値だけの性質だが、生存は、値が変わらなくても外の操作で失効する。
