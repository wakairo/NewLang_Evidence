# 3回目のサイクル・候補 7e5c57ce の審査（Track C）

対象は NewLang_Compiler PR #2436 の `7e5c57ce0a742aa0e3bdd24889fd7897c3799520`、比較は main `e39871c649e3e5f8b8540242664f070107b38fd9`。Rの証拠ではない。

| ファイル | 中身 |
|---|---|
| `vf.py` | 合流、構造体、sum、関数、書込みの乱数生成。Pythonで全数に近い入力を実行し、合否と値を照合。seed 0〜8,999 |
| `lpz.py` | loop、借用したsumやfield、特殊化した呼出しの乱数生成。seed 0〜8,999 |
| `big-*.txt` | 上の結果（`vf` は3,000以降、`lpz` は800以降の本数分）。`UNSOUND` と `WRONG` は0件 |
| `cls.py`, `shr.py` | `c17stop` の分類と縮小 |
| `fail.c`, `oom.py` | n番目のメモリ確保を失敗させ、4本で全8,651点を実行 |
| `pairs-candidate.txt` | #2430 の対と負例 |
| `loan-self-read/`, `copy-chain/` | `store(r, v)` を `loan_write(v)` の中で使う形だけがC17で止まることの切り分け（mainも同じ） |
| `usize-less-than-zero.nl` | 生成Cが `-Wtype-limits` に触れる最小例（mainも同じ） |
| `perf/` | 400段の代入と算術。候補はCHECK 0.1〜0.6秒 |
| `definition-vs-call.py`, `.txt` | 危険な定義32形を、呼ばない・安全な値で呼ぶ・別関数から呼ぶ・2回呼ぶ形で検査。受理は0件 |
| `pi.py` | `P3-INTERNAL` の縮小 |
