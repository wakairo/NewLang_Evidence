# #2529 1文字ずつCからPankを呼ぶ形の費用の内訳

基点は NewLang_Compiler `fb4fdf46`。コンパイラは変えていない。題材は #2518 の `wc -Lmw` と `fold -w20`（coreutils 9.11 に #2518 と同じ2つの修正を当てたもの）。

- `nl/`: Pank。`c163` と `c71` は #2518 のまま。`c163v` は書込み先を渡さず値で返す形、`wcrun` と `foldrun` は範囲で渡す形、`wccall` と `foldcall` は範囲の中で1文字ずつPankの関数を呼ぶ形。末尾が `a` のものは、条件を約束（`assert`）にして `--contracts=assume` で消す形
- `c/`: 同じ形のC
- `callers.py`: 呼ぶ側を作る。`unchecked.py`: 境目の確認を外した生成C（**もしも**の版。コンパイラにその機能は無い）
- `versions.py`: 版の一覧。`build.sh`: 全部を作る。`same.py`: 出力の比較。`measure.py`: 時間と命令数。`calls.sh`: 呼出しの回数。`pure.py`: Pankだけの形
- `out/`: 結果

入力 `u` は約3%が非ASCIIの作った文章で、#2518 の入力そのものではない（保存されていなかった）。

## 再現

```
# NLC=newlangc、S=configure（CC=gcc-14 --disable-nls CFLAGS=-O3）と make を済ませた coreutils-9.11
mkdir var; for f in c163 c163v c71 wcrun foldrun wccall foldcall; do (cd nl; $NLC --emit-c-library $f $f.nl; mv $f.[ch] ../var/); done
for f in c71a wcruna wccalla foldcalla; do (cd nl; $NLC --emit-c-library --contracts=assume $f $f.nl; mv $f.[ch] ../var/); done
for f in c163 c163v c71 wcrun foldrun; do for k in none null nonoverlap; do python3 unchecked.py var/$f.c $k > var/$f.$k.c; done; done
for f in c71a wcruna; do python3 unchecked.py var/$f.c none > var/$f.none.c; done
cp $S/src/fold.c fold.fix.c; patch fold.fix.c fold.fix.diff
python3 callers.py $S fold.fix.c callers; python3 inputs.py in
bash build.sh $S gcc-14 $PWD/bin-gcc; python3 same.py bin-gcc in; python3 measure.py bin-gcc in/u 40; bash calls.sh bin-gcc in/u; python3 pure.py gcc-14 in/a
```
