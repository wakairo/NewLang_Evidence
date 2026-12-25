# 第11回の独立原本（Track R、NewLang_Compiler #2510）

コンパイラを動かす前に固定した42件の原本と期待値、及び第2版3件。公開はCの判定の後。

- `orig/`：FIRSTの原本。`A01`〜`D06` が42件（A 10、B 12、C 14、D 6。正例26、負例16）。
- `orig/MANIFEST.json`：期待値。受理か拒否か、守るべき規則の節番号、確保と解放の順、Dの元になるCの契約。実値は各原本の `assert` にある。
- `orig/*.fix.nl`：負例の誤りだけを直した補助試料16件（件数外）。`orig/CANARY.nl`：偽の `assert` の対照（件数外）。
- `rev2/`：B05、C06、D02の第2版。FIRSTの原本は `assert` に `bool` どうしの `==` を使っており、仕様に無い書き方だった。直したのは `assert` だけ。
- `originals.tar.gz`：FIRSTでSHA-256を公開した一式そのもの。中身は `orig/` と同じ。

仕様は main `077e340f36412663fc3f73638d0a68ff152636be` と、#2510 の「仕様に足す文」。到達の正の数はFIRSTの版の17／26、誤受理は0／16（候補 `e77ffc07df388efffa2869b2297aa36bafe3d9d0`）。

記録：[FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2510#issuecomment-8057977170)、[基線と第2版](https://github.com/wakairo/NewLang_Compiler/issues/2510#issuecomment-8058020908)、[候補の測定](https://github.com/wakairo/NewLang_Compiler/issues/2510#issuecomment-8063630430)、[判定](https://github.com/wakairo/NewLang_Compiler/issues/2510#issuecomment-8063746989)。

照合：このフォルダで `sha256sum -c SHA256SUMS`。補助試料の一覧のSHA-256は、`SHA256SUMS` と同じ形の行（`<sha256>  <ファイル名>`、名前順）をつないだもののハッシュ。

    cd orig && LC_ALL=C sha256sum *.fix.nl | sha256sum
