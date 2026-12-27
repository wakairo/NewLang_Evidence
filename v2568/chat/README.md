# ChatGPTのチャットで、Pankのコンパイラが動くかだけを確かめる一式（#2568）

試験ではない。試験の問題は入れていない（`long.nl` は公開の練習用 `../b/cards/shelf` の段4）。流すのはオーナー。

- `kit/`：中身。`pankc`（置いていない）は、`../b` と同じ main `ba1dbf77` を、箱 `pank-b` で `-DCMAKE_EXE_LINKER_FLAGS="-static -s"` を足して組み立てた物。Linux x86-64 用で、ほかの部品は要らない。
- `expected.txt`：こちらの箱での出力。返事の `sha256` と見比べ、本当に動かしたかを見る。渡す一式には入れない。
- `paste.txt`：貼る文。
