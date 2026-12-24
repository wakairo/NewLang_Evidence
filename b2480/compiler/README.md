# B #2480 — 本物のコンパイラの写しでの試作（使い捨て）

基点は NewLang_Compiler main `3205cd0e`。`copy.patch` が写しの全差分（9ファイル、+1,194／−25）。**mainには入れない。** 仕様の提案でもない。
`b2480_` で始まる操作は試作のための仮の名前。`b2480_release` は仮の unchecked。

```sh
git worktree add --detach /tmp/pw 3205cd0e && git -C /tmp/pw apply $PWD/copy.patch
CC=gcc-14 cmake -S /tmp/pw -B /tmp/fb -G Ninja -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release && ninja -C /tmp/fb newlangc
```

| | |
| --- | --- |
| `loan.py NEWLANGC OUT` | リンクを読んで進む `loop` と貸出の37例 → `out/loan.txt` |
| `setcase.py NEWLANGC OUT` | 実行時に大きさが変わる集合の53例（反例1〜7、9〜11を含む） → `out/setcase.txt` |
| `s3run.py NEWLANGC V2480 pank/s3.nl core [O2\|ASAN]` 、`pank/c1.nl change1` など | Track Vの固定試料との照合 |
| `vfaults.py NEWLANGC V2480 pank/s3.nl` | Vの誤り17件とG1、変更1、3 → `out/vfaults.txt` |
| `mut.py COPY WORK loan.py setcase.py` | 守りを1つずつ外す（17通り、約5分） → `out/mutations.txt` |
| `sweep.py 元のnewlangc 写しのnewlangc リポジトリ` | 既存の全 `.nl` の判定と生成Cの比較（2,401件、差0） |
| `bench.py COST.py V2480 BM.c 個数 回数 CPU` | 速さ。`COST.py` は `v2480/pank/cost.py`（`a4be63984c54`）、`BM.c` は `pank/bm.nl` の生成C → `out/1000-*.txt` 、`out/1m-*.txt` |

「リンク1語」は、写しが出したCの `Option<ptr>` を1語へ書き直した版で、コンパイラの変更ではない。

## 限界

- 反例4（`loop` を回るたびに集合を入れ替える）と9は、今回の規則ではなく、既存の別の制限が止める。集合を `loop` で運ぶこと自体が、まだできない。8は `consume_array` が無いので書けない。
- 確保と「つなぐ」を1つの操作（`b2480_add`）にまとめた。そのためVの誤りA1は、模型では止まるが写しでは止まらない。
- 集合は `ref<read, LifetimeDomain>` で渡す。「書込みの権限を持つ集合」を関数へ渡す形は使っていない。
- ノードの参照は、`if` 、`match` 、`loop` をまたげない。取り直す。
- 残ったノードを放置して集合を閉じても、漏れは検出しない。
- 守りの17通りのうち6通りは、外しても悪い例が通ることを見つけられなかった。要らないことの証明ではない。
- 乱数の試験は、写しには流していない。
