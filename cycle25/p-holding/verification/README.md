# 固定候補の焦点試験と追跡台帳

固定 `be91af3887145abbb8812c8962ead4fdf05cb8e3`、tree `257452e65fa1874c8b3232084af5c0d949f557cd`。GCC14.2 Release と curated LLVM23.1.3 の CMake 構成。実frontend の SHA-256 は `a696e337b110c938c6ae7d9c695ab4be8c1b88ba3b7c0412f3ac54911a3f6765`。

焦点CTestの初回20/20は665.38秒。恒久 `p2557_holding.integration` は3.64秒。通常CLIの追跡コーパス3,034/3,034で exit と先頭診断が台帳と一致した。原本2件の `--audit-summaries` は exit 0。一般の数値・書込要約による answered は0で、端末側は実呼出しに相対条件を代入して ordinary body を検査する。

初代prototypeのみの `stage1-verdicts.tsv` では正規の型完成・depositと同一variantの置換は到達し、完全原本は端末関数の `P8-SIGNATURE-PRECISION`。次の `stage2-initial.tsv` はCHECK/C17を通過した時点の記録で、この後のnative停止は上位の `first-c17-failure` に保全した。MのLetter原本の基線CHECK/C17はいずれも `SUM-PAYLOAD-PROFILE` でnamed出力を維持した。

`archive-candidate-restore.tsv` は重点記録のGitHub復元照合で、34個のmanifest対象と展開後444ファイルのバイト一致を示す。本記録のCTestは焦点20件。全1,478件の結果は別途記録する。
