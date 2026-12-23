# gcc 13.3 が、正しいCから書込みを1つ落とす

**その後**: 既知で13.4で修正済みの GCC PR114207 と確定した。今のmainが出すCでも起きる。扱いは https://github.com/wakairo/NewLang_Compiler/issues/2443 。下は、わかる前の記録。

#2437 の乱数検査（seed 30045）で見つけた。Pankのcompilerが出したCは正しく、gccの最適化だけで結果が変わる。

- gcc: Ubuntu 13.3.0-6ubuntu2~24.04.2（x86_64）。比較のclangは 18.1.3
- 再現: `gcc -std=c17 -O2 store-lost.c && ./a.out`
- 正しい出力: `1 0 3 ys2=0 | 1 0 3 zs2=0`
- 誤った出力: `1 0 3 ys2=6 | 1 0 3 zs2=6`

`i < k` で回る `loop` の中で、`i < 2` でない側の `if (i < 3) ys[i] = 0;` が、`i == 2` の時に実行されない。

| ファイル | 中身 |
|---|---|
| `store-lost.c` | 最小化したC。終了codeは常に0なので、出力で判定する |
| `generated.nl`, `generated.c` | 元のPankのsourceと、compilerが出したままのC。誤ると `assertion failed` で終了134 |
| `start.c`, `reduce.py` | 最小化の出発点と道具。行を消して、未初期化の警告がなく、ASan/UBSanで正しい値になり、-O2で値が変わるものだけを残した。`start.c` を `r.c` という名前で置いて使う |
| `matrix.txt` | オプションごとの結果 |

わかっていること。

- `store-lost.c` は `-O2`、`-O3`、`-Os` で誤る。`-O0`、`-O1`、`-O2 -fno-tree-vrp`、clang（`-O0`、`-O2`）では正しい。
- `generated.c` は `-O2` と `-Os` で誤り、`-O3` では正しい。どの最適化で出るかは、周りのコードで変わる。
- `-fno-strict-aliasing`、`-fwrapv`、`-fno-inline` では直らない。`-O2` で試した約25個の個別の最適化のうち、止めて直ったのは値の範囲の伝播（`-fno-tree-vrp`）だけ。
- UBSanを付けると、`-O2` でも正しくなる。サニタイザ付きの試験だけでは見つからない。
- 手で短く書き直したCでは再現しなかった。形に敏感なので、`store-lost.c` を書き換えずに使うのがよい。

わかっていないこと: gccの既知の不具合かどうか、ほかの版での結果、今のmainが受け付けるPankのsourceからも同じ形が出るか（近い形32通りのうちmainが受理した24通りでは出なかった）。
