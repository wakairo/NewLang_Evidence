### OBSERVATION.md — 補助対照の観測方法

元の LLVM 無効 Release 済み `newlangc` を SHA-256 で照合して共用する。元の45分枠は 2026-12-17 06:30:20–07:15:20 UTC。各原本について、通常 CLI の契約オプション省略・`--contracts=check`・`--contracts=assume` の順に、通常 CHECK と stdout への C17 発行を別々に実行し、終了状態、stdout、stderr の実バイト列を記録する。03 は静的観測までとする。

01・02 で発行に成功した場合、最初の stdout の C17 bytes を保全し、一切修正せず GCC の `-std=c17 -pedantic-errors -Wall -Wextra -Wpedantic -Werror` で O0 と O2 をビルドして、元の unit entry を各1回実行する。元 entry の期待は終了値0、stdout・stderr 各0 bytes。原 C17 を比較し、helper に属する assertion の条件と診断・trap 分岐を、unit entry の assertion と分けて記録する。

明示 assume でも算術値を観測できるよう、別ファイルの `PROBE.c.in` を使う。原 C17 を変更せず include し、観測用翻訳単位内だけ元の C `main` を別名にする。 `@ORIGINAL@` は保全した原 C17 への相対パスに置換する。 `@HELPER@` は、原 C17 の定義に現れる唯一の static な `uint8_t`（又は `unsigned char`）を一つ受け同型を返す関数の C 識別子に置換する。普通の unit entry がその helper を呼ぶことも生成 C 上で照合する。対応が一意に確認できない場合は観測用実行を未実行と記録する。各派生 C の bytes／SHA-256 を原 C17 と別に記録する。

観測用翻訳単位も同じ strict C17 O0/O2 でビルドし、各実行へ普通の C の argv から入力を渡す。01 は入力0・5・11で stdout がそれぞれ `13\n`、`19\n`、`8\n`。02 は入力0・1で `0\n`、`233\n`。各実行は終了値0・stderr 0 bytes。元 entry と観測用 native は各コマンド10秒で打ち切る。静的・発行・strict ビルドで止まる場合は観測できた層と後続の未実行を分ける。元 FIRST の負例・偽の契約は再実行しない。
