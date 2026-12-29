# 第25回 §18.1c 六操作の固定候補

基点は実 main `34a0c9efbb37f42fcb3c612f00dcac343d179876`。候補 `be91af3887145abbb8812c8962ead4fdf05cb8e3`、tree `257452e65fa1874c8b3232084af5c0d949f557cd`、GCC 14.2 Release の実行ファイル SHA-256 `a696e337b110c938c6ae7d9c695ab4be8c1b88ba3b7c0412f3ac54911a3f6765`。この記録は固定候補の重点計測。全登録の走行結果は後続の記録に保存する。

実 owner の whole move、字句貸出し、一回の whole `replace`、実 displaced value の非逃避返却、成功／失敗別の処理、元の責務の終端をつなぐ。定義では formal の各 variant を別に検査し、payload を持つ variant の ptr、Allocation、LifetimeDomain の位置・対象型だけを保存する。実呼出しでは origin/incarnation、その実 Domain、全 BackingRegion を照合し、通常本体で貸出しと raw の条件を確かめる。到達する正常辺と Return では、元の root の終了、元 Allocation の消費と backing 解放、元 Domain の終了をそれぞれ同じ世界で確認する。生成 C の variant 別本体は、その実呼出しが保有する sealed CHECK 本体と対応する。

通常 CHECK と named C17 は11形で成功。2原本の SHA-256 は `exact-native.nl` が `4d3f5f2bd4c05d35900817f903d5c685ae0de9fec395a09f5002b4c421662b6a`、`letter_case.pank` が `952b7a615ee994ca499fb6144d85ec6765fa0c5dabb016df3c6de7167fdc0646`。GCC 14.2 と Clang 23.1.3、strict C17、O0／O2、通常と ASan＋UBSan で144実行が成功。両原本では、成功時に二確保・元の順に二解放、初回確保失敗時に解放0、二回目失敗時に初回の実領域だけ解放。Node は40-byte、Letter は1-byte。実行内の assert で旧値・新値を確認した。

拒否は8局所対照と1境界で、CHECK と named C17 の exit 3、先頭診断、named 出力のバイト保持を確認した。範囲の境界 `sealed_carry.pank` は、Domain 単独の `Ready(LifetimeDomain)` に対する `finish_permit(Permit)` の独立定義が `P8-SIGNATURE-PRECISION`。この入力はループ検査の前で止まる。拒否入力の C 出力は既存ファイルの sentinel のみ。

通常 CLI の stdout/stderr、生成 C、named 出力比較、ネイティブの全 stdout/stderr と台帳を圧縮して保存した。`run-native-final.py` は添付の `trace.c` を使い、`exact-native`、`letter_case`、`corresponding`、`holding-same-variant-helper`、`empty`、`held`、`explicit-return` の C をこの順に受け取る。初回の C17 後のネイティブ停止は上位の `first-c17-failure` に保全した。
