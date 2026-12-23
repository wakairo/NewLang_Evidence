# GCC PR 114207: 既知で修正済みの誤最適化が、Pankの出すCで起きる

2026-12-23。Compiler main 151ddf83、#2437 の再現例は branch `claude/project-thread-lhln6m` の `p2437/gcc`（bd059560）。

## 結論

- 原因は [GCC PR ipa/114207](https://gcc.gnu.org/PR114207)。12.5、13.4、14.2で修正済み。Pankのcompilerの不具合でも、Cの未定義動作でもない。
- #2437 が持ち込んだ問題ではない。main 151ddf83 が受理する普通のsource（`lp.nl`）でも、`gcc-13 -std=c17 -Os` で誤る。
- `gcc-13` を直したUbuntu 24.04のpackageはまだない（13.3.0-6ubuntu2~24.04.2 が候補の最新で、再現する）。同じUbuntuの `gcc-14`（14.2.0-4ubuntu2~24.04.2）は直っている。

## 最小の例

`min.c`。要点は次の関数。正しい出力は 0、誤ると 6。

    struct A { unsigned char e[3]; };
    __attribute__((noinline)) static void f(struct A *a, size_t x) {
        unsigned char *p = a->e;
        if (x == 2) p[x] = 0;
    }

`f` の中の書込みは残る。間違うのは呼出し側で、「`f` が書くのは先頭の要素だけ」という誤った要約を信じ、`a.e[2]` を書込み前の6に置き換える。

## 未定義動作がないこと（min.c、C17の条文で）

- 寿命・未初期化: `a` は `main` の自動変数で、呼出しの間は生きている。3要素とも初期化済み（6.2.4、6.7.9）。
- 範囲: `p` は `a.e` の先頭を指し、`x == 2` の時だけ `p[2]` に書く。長さ3の配列の中（6.5.6p8）。
- 別名: 宣言された型 `unsigned char` のobjectを、同じ型のlvalueで読み書きする（6.5p7）。`restrict` はない。
- 順序: 書込みと読取りは別の完全式で、同じobjectへの順序のない副作用はない（6.5p2）。

`store-lost.c` も同じ点を読んで確認した。書込みは `i >= 2` かつ `i < 3` の時の `data[i]` だけ。内側の `binary_4` は外側の同名の変数を隠すが、初期化子は自分自身を読まない。
`-fno-strict-aliasing`、`-fwrapv`、`-fno-delete-null-pointer-checks` を付けても誤りは変わらない。`-fno-ipa-modref` だけで直る。

## GCCの中で起きること

1. evrpが `if (x == 2)` を使い、`p + x` を `p + 2` に変える。`-fno-tree-vrp` で直るのはこのため。
2. 直後のmodrefが書込み先を要約する。`&a->e` に出会うと、数えてあった `+2` を上書きして捨てる（`unadjusted_ptr_and_unit_offset`）。13.3のdumpでは `Parm 1 param offset:0`、正しくは2。
3. 呼出し側のFREが、要約を信じて古い値を使う。

`results/fix-only.txt`: GCC 13.3.0 の配布sourceを同じ設定で2回ビルドし、この修正だけの有無で比べた。無いと誤り、有ると6つのCすべてが正しい。`run_fix_only.sh` が使った手順。

修正は `gcc-fix-477e905d.patch`（13系。12系は e098149b、14系は f2e98084、いずれも2024-07-22）。

## 版ごとの結果

`results/versions.txt`。Docker公式の `gcc:<版>` で、6つのCを `-O2`、`-O3`、`-Os` で実行した。行頭に並ぶのが誤った組合せ。`w_` は下の回避策を付けたもの。imageのdigestは `results/images.txt`。

| 誤る | 正しい |
|---|---|
| 12.3、12.4、13.1、13.2、13.3、14.1 | 11.5、12.5、13.4、13.5、14.2、15.3、16.2 |

問題の行は2020年10月から（GCC 11）あるが、試した例は11.5では誤らなかった。11系が安全だと示したわけではない。
2025年以降の15.1と16.1も、`store-lost.c` と `generated.c` の `-O2` だけを試し、正しかった。

## 回避策（利用者が影響する版を使う場合）

- 利用者側: `-fno-ipa-modref`。
- 出力側: `w_min.c` の先頭3行。影響する版の時だけ `#pragma GCC optimize ("no-ipa-modref")` を有効にする。6つのCすべてが、影響する6版で正しくなった。GCCの文書は `optimize` をdebug用で製品向きでないとしているので、採るなら全試験で確かめる。もっと固い案は、影響する版で `#error` か `#warning` を出すこと。
- `(uint8_t *)p` のように `->elements` を使わない形（`min_cast.c`）でも消える。ただし、構造体の途中の配列などには使えず、全体の回避にはならない。

## 試し方

`run_versions.sh <版>`。Cを `/tmp/v` に置く。`store-lost.c` と `generated.c` は上記のbranchから取る。

## その後

`#pragma` の案は採らなかった。サポートするGCCを14.2以降と定め、古いGCCでは生成Cとcompilerのbuildをエラーで止める（Compiler #2443、PR #2446、main 6eb45536）。
着手前のmain 151ddf83 で、gcc-13（13.3.0）とgcc-14（14.2.0）の全試験の合否は同じ: `results/ctest-gcc13-gcc14.tsv`。`run` が合格、`fail` が不合格。
