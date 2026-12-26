# 第13回 Track R 独立原本

[NewLang_Compiler issue #2523](https://github.com/wakairo/NewLang_Compiler/issues/2523) の独立検証の原本、期待値、測定の手順と結果です。期待値は、コンパイラを動かす前に固定しました。

| 場所 | 内容 |
| --- | --- |
| `v1/orig/` | 最初の版の202ソースと、期待の一覧 `manifest.json`（受理か拒否か、規則の節、誤りのある行、読みの印） |
| `v1/gen/`、`v1/freeze.sh` | 最初の版を作ったスクリプトと、固定のスクリプト |
| `v2/orig/`、`v2/make.py` | 第2版の28ソースと期待の一覧、作ったスクリプト |
| `v1/run.py`、`v2/run.py` | 測定の手順（同じ内容）。`run.py NEWLANGC OUTDIR` |
| `results/*/raw.json` | 測定の生の結果。各コマンドの終了値と、出力の末尾3000文字まで |
| `results/compare.py`、`compare-output.txt`、`tally.py` | 集計のスクリプトと、比較の出力 |

- 対象：main `fb4fdf46786330fbc5faffdc7bafcf24e0b5e110`、候補 `4d83a10d0b708e77d5bffb6e15fa27d2734012e5`
- 環境：Ubuntu 24.04 x86_64、GCC 14.2.0。compiler は `-DCMAKE_BUILD_TYPE=Debug -DNEWLANG_FRONTEND_ONLY=ON` で作成
- 測定時は `v1/` の中身が作業フォルダの直下にあり、`v2/` がその下にありました。`make.py`、`compare.py`、`tally.py` はその配置を前提にします。`run.py` は今の配置のまま動きます。

## 固定した値との照合

| 記録 | SHA-256 |
| --- | --- |
| FIRST の「全体」 = `v1/SHA256SUMS` | `e91066de6932e730b039ab13fe3954c16046153a56b63374a311eee78256b7f1` |
| FIRST の「期待の一覧」 = `v1/orig/manifest.json` | `925e3f6a35d22aca89e4453b1ff85aab1aef858c291a440bee546932fc7f9375` |
| 第2版の「全体」 = `v2/SHA256SUMS` | `e298b9ddd07b68c58f73de9fb5efbdac4453345aa26a1cfbd6f9f2f9b1296e4b` |
| 第2版の「期待の一覧」 = `v2/orig/manifest.json` | `ebb4dc95b84ac300a81c715b7489a3a2d110f379aabe4e9291384006c26e26a7` |

`SHA256SUMS` は、この階層の全ファイルの一覧です（`sha256sum -c SHA256SUMS`）。`v1/SHA256SUMS` と `v2/SHA256SUMS` は、固定した時のままの一覧です。`v1/SHA256SUMS` では、ソースと `manifest.json` を `orig/` からの相対名で書いています。

## 読む時の注意

- issue の裁定で「§5.6 が定義していない」とされた変換を、A01、A08、B10、C10 と、最初の版の「無関係な宣言を足した形」が含みます。期待は変えていません。数え方は issue の結果を見てください。
- 測定の結果は、この原本の範囲での観測です。コンパイラ全体の正しさを示すものではありません。
