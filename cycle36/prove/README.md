# 外の検証ツールへ、C17を通さずにつなぐ試作（#2704、第36回）

コンパイラ（wakairo/NewLang_Compiler、branch `claude/project-thread-u95zfd`、`96ed4a7a`、mainには入れない）が、検査した意味と「証明すべき項目」を出し、ここの道具がZ3に聞きます。

```
newlangc --verification-ir SOURCE                                   # 意味と、項目の一覧（ソルバーは使わない）
python3 prove.py  --compiler newlangc SOURCE [--rules FILE] --json ANSWERS     # Z3に聞く
python3 duties.py --compiler newlangc SOURCE [--rules FILE] [--from go] --answers ANSWERS   # 一覧と答えを照合する
```

要る物は Python 3、`z3`（5.5.0で確認）、試験には gcc-14 と clang です。

## 信じる部分

**ソースからこの式への変換は、証明の外です。** 名前、型、評価の順番をCHECKと同じ結果から取るので、CHECKがそこで誤れば、ここも同じに誤ります。Z3、この道具、契約ファイルの文も同じです。だから、乱数と全入力の照合で確かめています。

**答えを出した道具が、使った前提を正しく言う事も、信じる部分です。** 照合は、書かれた前提が使えるかを見ますが、書き落とした前提には気付けません。破れる `assert` に「前提なしで示した」と書けば、そのまま confirmed になります（Fの指摘）。

## 照合の答え

| 答え | 意味 |
|---|---|
| confirmed | 示した。前提も全部 confirmed |
| conditional | 前の `assert` か操作を通った実行についてだけ示した。その前提は示せていない |
| assumed | 外から置いた `requires` の下でだけ示した |
| failed | 破れる入力がある（入力を出し、IRの上で動かして確かめる） |
| open | 時間切れ、未対応、または前提が示せていない |
| missing | 誰も答えていない |
| rejected | 別の版や幅の答え、または前提に使えない物（自分自身、後の操作、誰も言っていない仮定）に頼る答え |

最後の行は、全部 confirmed で、一覧に抜けも無い時だけ `ALL CONFIRMED` です。ほかは `NOT FINISHED` で始まり、件数と、一覧が途中で止まった所の数を書きます。コンパイラの言葉（by-check）は、操作の項目にだけ使えます。来る入力が無いために成り立つ時は、ソースの条件と `assert` のためか、外の `requires` のためかを分けて書きます。

## ファイル

| ファイル | 中身 |
|---|---|
| `ir.py` `terms.py` `rules.py` `prove.py` | 読み取りと実行、2つの式（ビット列と整数）、契約ファイル、Z3への問い |
| `duties.py` | 一覧と照合。`--from go` は、`go` から届く入力で見て、呼出しを1か所ずつ開く |
| `llvm.py` | 同じ出力からLLVM IRを書く、2つ目の使い手 |
| `judge_t.py` | Tの `numbers.py`（全131,072入力の正解）との照合 |
| `controls.py` | 答えを落とす、別の版、循環、などの対照 |
| `fuzz.py` `optable.py` `cases.py` `mutants.py` | 乱数、操作と型の総当たり、正誤の対、道具をわざと壊す試験 |
| `corpus.py` `stops.py` | リポジトリの全 `.nl`：判定が変わらない事、どこまで読めるか、断った時にどこで止まるか |
| `asserts.py` `ported.py` | `assert` の中の計算の使われ方と、移植したプログラムで足りない操作 |
| `RESULTS.md` | 数 |
| `REFUSED.md` | 断った時に、どこまで列挙でき、何が失われるか（試作Cの1枚） |
| `../cut/` | 次の回のための先行。断られた場所で止まる写し |

## 範囲

固定幅の整数、`usize`、`bool`、`let`、計算と比較、`if`、`&&` と `||`、`assert`、`return`、普通の関数。メモリ、`ref`、`loop`、再帰、`match`、Cの関数は `unsupported` と、場所つきで答えます。2つの `ref<write>` が別だという仮定は、どこにも置いていません。
