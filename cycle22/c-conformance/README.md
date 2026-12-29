# 第22回の仕様適合用の固定対照

基点は Compiler `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`、GCC 14.2 Release frontend-only。同じ source を CHECK と通常 C17（実行単位は `--emit-c17-to`、ライブラリは `--emit-c-library`）に渡した。第18回の S30 は [別に保全した原本測定](../c-baseline/) にある。

| 固定した形 | CHECK | C生成 | native |
| --- | --- | --- | --- |
| ループ内で追加し、満杯で確保・コピー・入替え | 成功 | 成功 | 全成功、最初の確保失敗、伸長時の確保失敗 |
| 同じ実 Domain を持つ積を分解・組み直して continue | `P14-LOOP-CARRY` | 同じ | 未到達 |
| 外に積を置き、中の Copy 欄を貸して更新する対照 | 成功 | 成功 | 値3と終了を確認 |
| 直接 local `ptr` 自体を `loan_write` で貸して置換 | `LOCAL-LOAN-PROFILE` | 同じ | 未到達 |
| §18.1c の `deposit` で実旧値を返す | `SUM-PAYLOAD-PROFILE` | 同じ | 未到達 |

バッファの試料は一つの owner、容量1から4への伸長、三つの反復、追加済みの値の保持を確認する。作成時に使った禁止名、assert に読取りを直接置いた形、同名の束縛の診断はファイル名で区別した。正例の固定 source は `growing-buffer.nl`。この新しい対照を S30 の合格には数えない。

通常生成 C と observer を GCC 14.2 と Clang 23.1.3 の厳格 C17 の O0/O2、両コンパイラの ASan+UBSan で実行。各実行で `calloc` と `free` を観測した。通常は3要素を保持し、確保2回、古い領域・新しい領域の順に解放。最初の失敗は0要素・確保1試行・解放なし、伸長時の失敗は先の1要素と値65を保持・確保2試行・元の領域だけを解放。検査用 C は変化を観測し、Pank の値の assert は通常の契約検査で実行した。

再測定は次のように実行できる。サニタイザ版は `-O1 -g -fno-pie -no-pie -fsanitize=address,undefined -fno-sanitize-recover=all` を指定した。

~~~sh
newlangc --check growing-buffer.nl
newlangc --emit-c-library growing-buffer growing-buffer.nl
gcc-14 -std=c17 -pedantic-errors -O2 growing-buffer.c growing-buffer-observer.c \
  -Wl,--wrap=calloc,--wrap=free -o growing-buffer-native
./growing-buffer-native
~~~

[第22回の M 判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171222835)
