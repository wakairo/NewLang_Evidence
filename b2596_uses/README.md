# 呼ぶ側が使った事実の記録（#2596、Track B、2026-12-28）

main `64ecc574` の `--check` だけを使う。コンパイラは変えていない。Cは作らず、実行もしない。設計は #2596 のTrack Bのコメント。

- `uses.py`：使った事実を求める。1つの関数だけ本体を残し、呼ぶ先を「署名が許す一番弱い実装」に替えて検査する。通れば、何も使っていない。通らなければ、呼ぶ先の事実を全部戻し、要らない物を1つずつ外す。事実の種類は、ファイルの頭の説明にある。記録は「関数と、どの `ref` の引数が同じ場所か」の組ごとに持つ。
- `swap.py`：関数を1つ別の実装に替え、記録に「どの関数はやり直さなくてよいか」を聞き、省けると答えた物を全部、今の検査（本体を開く）で見直す。`MISSES` が外れ。`--forget 種類` は、その種類を記録からわざと落とす。
- `gen.py`：呼ぶ先の事実に頼る小さい乱数のプログラムを作る。`example.nl` は手で書いた例。
- `refused.py`：今の検査が断るプログラムで、どの関数も1つずつなら通ってしまう物が無いかを見る。
- `havoc.py`：`b2567_swap/` の物に、型を少し足した版。`pack.py` は結果を縮める。

```
python3 gen.py NEWLANGC g4 400 4
python3 swap.py --mutants 3 NEWLANGC /tmp/w out.json g4/*.nl
python3 swap.py --mutants 3 --forget shape NEWLANGC /tmp/w out.json g4/*.nl
```

`results/`：`g4` と `ts2` は、道具を直し終えてから初めて流した乱数（自作の種4の400本、Tの `refs.py --write 7000 400`）。`g2` は種2の1,000本で、道具を直す間にも使った。`r` は普通の短い39本、`sheet`、`web`、`book` は長い3本（4つに分けて流した）。`book` は、最後の直し（範囲の書き方2つ）の前の版で流した。`forget.txt` は記録をわざと落とした時の外れの数（後ろの3行は、`lo` と `ge` の出るプログラムだけを選んだ物）。`*.json.gz` は記録と、入替えごとの答え。

知っている限界：
- 替えた実装は、署名だけの物、使われた事実を守る物、そこから事実を1つ外した物、字を1か所変えた物。人が書き直した物は、次の節。
- 組ごとに記録を持つのは、同じ名前を2つの引数に渡した時だけ。ほかの重なり（structとその欄、同じ `span` の2つの要素、同じ場所の2つの名前、たどれない場所）は「本体を見た」と記録する。`overlap_swap.py` がその試し。これを足す前の版（`6b2fb31a` まで。`results/` の `overlap_swap.txt` 以外は全部この版）は、重なりのある呼出しを省けると答えた。
- 「書かない」は、字の上で書けないか、呼んだ後の数が前と同じと示せる時に認める。製品の効果の記録より粗い。
- 使った事実の組は1通りとは限らない。どれを選んでも外れにはならず、やり直しの数だけが変わる。

## AIが書き直した別の実装（2026-12-28）

`rewrites/` はTrack B（この道具を作ったAI）が、同じ要求のまま別の作り方で書いた実装。`swap.py --with DIR` で使う。題材は、第19回の独立Rの原本（`archive/cycle19-r-originals` の `pos/`）、上と同じ普通のプログラム、Vの棚の札（`claude/project-thread-k5upkk` の `v2568/same/run/pank/`）。

- `chosen-first/`：57個。`pick.json` の決まりで、記録を見る前に選んだ。mainが通す34本から、呼ばれる関数のうち一番長い物と、届く呼ぶ側が一番多い5行以上の物を1つずつ。`main` の値の確かめと解放の回数は、書き直した後も原本と同じ（GCC、Clang、GCCのASanとUBSan）。
- `find/`：Vの比較で、別の会話のAIが書き直した `find`。
- `used-a/`、`used-b/`：14通り。呼ぶ側が事実を使う関数だけを、記録を見てから選んだ。割合の数には混ぜない。
- `same_answers.nl`：`used-` のうち、今の検査が呼ぶ側ごと断る4通りが、元と同じ答えを返すことを動かして見る。
- `minimum.py`：小さい方を返す関数を `return` で書くと、呼ぶ側が「結果 <= 引数」を使えないことを見る。

```
python3 swap.py --naive --with rewrites/chosen-first NEWLANGC /tmp/w out.json pos/S*.pank      # mainが通す33本
```

## 入口の `assert` を呼ぶ所で照合する（案ア、2026-12-28）

`stops.py` は、関数の入口の `assert` を、呼ぶ所の事実だけで示せるかを1つずつ聞き、「示せた、残った」を出す。合否は変えない。示すのに使った事実（`why`）は、安全の記録（`uses.py` の `record`）とは別に持つ。`--swap` は関数を替え、省けると答えた照合を全部、本体を開いて聞き直す。`gen_stops.py` は、入口の `assert` を持つ乱数のプログラムを作る。結果は `results/stops/`。

```
python3 stops.py --swap NEWLANGC /tmp/w out.json shelf.nl
python3 gen_stops.py NEWLANGC s2 1000 2 && python3 stops.py --swap --mutants 3 NEWLANGC /tmp/w out.json s2/*.nl
```

限界：入口と見るのは、前に作用の無い `let` しか無い `assert` だけ。替えた実装が途中の関数の安全の証明を壊す時は、今の検査が問いの前に断るので、照合は確かめられない（`unsafe`）。`keep` と `shape` をわざと落とす試しは、この道具ではしていない。

## 製品の要約と突き合わせる（段B、2026-12-28、PR 2602 の `bac820e9`）

- `product.py`：`--audit-summaries` が書き出す要約を、上の事実の形に直し、(1) 今の検査で示せる事実と比べ、(2) 呼ぶ先を全部「要約が言う事だけを守る一番弱い実装」に替えて、呼ぶ側が通るかを見る。要約の無い呼び先と、`apart` なのに重なるかもしれない呼び先は、本体を残す。段Cの切替えの代わりで、製品が要約で決めた結果ではない。`results/product/`：`short` は第18回と第19回の独立Rの原本の短い68本と、Tの普通のプログラム5本。`long` は長い16本（11本はmainが断る）。`random120` は `gen.py` の種8の初めの120本。
- `overlap_all.py`：Fの `overlap.py` と `ownoverlap.py` の場所の組を全部、再帰でない呼出しに直して流す。`--audit` で、製品の要約が `apart` を求めるかも見る。結果は `results/overlap_all.txt`。
- `final_check.py`：保存した記録だけで、もう一度検査する。比べるために、事実を1つずつ別々に外して通った物を全部一度に外した記録も作る。結果は `results/final_check.txt`。
- `results/forget_fixed.txt`：直した版で、記録を1種類ずつ落とした9つの版の外れの数。
- `results/g8.log`：直した版での、新しい種8の乱数1,000本。`results/book_fixed.log`：直した版での `book`（4つに分けた）。

## 引数の範囲の例（Vの第20回、#2568、2026-12-28）

`shelf20/`：Vの `v2568/audit20/sealed/items/1g/shelf.nl`（`branch.nl`、正常な変更1）と、`more <= 256` の分岐を外した `no.nl`（断られる）、`assert` に替えた `assert.nl`、`more` の型を `u16` にした `type.nl`。`product.py`、`stops.py --swap`、`swap.py --mutants 8`、`final_check.py` で見た。`get_size` の「結果は65,535以下」を `read_all` が使うので、結果の範囲に頼る普通のプログラムの例になる。動かしてはいない。
