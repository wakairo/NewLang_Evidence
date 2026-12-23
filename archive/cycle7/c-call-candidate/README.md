# 第7回の通常関数呼出し候補（Track C）

Compiler commit `7fda7b82b317a1f53311123f6a1629488ec9b545`、tree `4105a2bd938f9590e56613b1ea4cc44ccd70c065` を GCC 14.2.0 で別にビルドした。`t2_fn.nl`、`t2_inline.nl`、`t2_helper.nl` は [固定した基線](../c-baseline/README.md) の原本を使用。`t2_relay_c.nl` は C の中間関数を1段追加した対照で、このディレクトリに収録した。

4形は通常 CLI の CHECK と C17 出力を通り、GCC 14.2.0 の strict C17 O0/O2 で56/56（各形×最適化2×条件7）の native 実行結果と解放列が一致した。全成功と、最初から3番目までの各確保がその回だけ失敗する条件、以降も失敗する条件を含む。さらに同じ生成 C を GCC 14.2.0 の ASan と UBSan で計測し、O1 の28/28で同じ結果を確認した。

`native.json` は通常の正例、`native-sanitizers.json` は sanitizer 付きの実行、`resume-check.json` は一時停止の前に行った中間関数の再確認を収録する。通常の測定は [基線の検証スクリプト](../c-baseline/verify_t2.py) を使った。これは C の既知入力の測定であり、独立 R の新規入力と全件回帰には合算しない。
