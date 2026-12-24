# p2475：実行時に選んだリンクへの書込み

Compiler [#2475](https://github.com/wakairo/NewLang_Compiler/issues/2475) の道具と結果です。基点は main `3205cd0e`、候補は `32e0688`（branch `claude/project-thread-31rtar`）。候補は採用前で、採否はCが記録します。

| 場所 | 中身 |
| --- | --- |
| `gen/fuzz75.py` | `COMPILER 件数 seed [native]`。関数、条件つきの挿入、途中のreturn、`ptr` の選択を含む乱数の例を、全経路を数え上げる判定器と比べる。環境変数 `LOOP=1`、`SPLIT=1` で形を足す。**選んだ `ptr` の解放は作らない**（下の教訓） |
| `gen/shrink75.py`、`tools/red.py` | 縮小 |
| `gen/primary.py` | どの経路を代表にしても生成Cが同じかを見る。`tools/debug-build.patch` を当てたcompilerが要る |
| `gen/tmatrix.py`、`gen/ptrfn*.sh`、`types/` | 要素の型と関数の形の組 |
| `placements/` | 同じ条件つき挿入を、置き場所を変えて書いた例。名前が `BAD` の版は1か所だけ壊した負例 |
| `chosen-ops/` | 選んだ `ptr` に、解放・取出し・書込み・再選択などを1つずつ行う例。範囲外の読取りの最小例 `later*.nl` も含む |
| `tools/shared_writer_check.py` | `p1393` の18例のnative比較 |
| `tools/m81.sh`、`results/t2481-public.tsv` | Track Tの公開集合（#2481）の測定と結果。非公開分は開いていない |
| `results/fixed4000.txt` | 固定4,000行の集計 |
| `limits/` | 上限の点検（下の節） |

## 上限の点検（`limits/`、候補 `95b2d56`）

統合した候補 `b026fb8a` が、途中の `return` が64個を超えるプログラムで、解放済みのノードを読む例を受理した（Track Fの発見、最小例は `uaf.nl`）。普通の大きさの乱数では、上限に届かないので見つからない。

- **上限を下げたcompilerを作る。** `PATH_WORLDS=3`、`PATH_CHOICES=2`、`NL_SEMANTIC_MAX_REF_ALTERNATIVES=2`、`NL_CONTROL_MAX_EXITS=3` へ1つずつ下げてbuildし、いつもの例をそのまま流す（`fa.py BUILD名`）。小さな例でも上限の先を通るので、数分で全部の上限を試せる。結果はどれも誤受理0/800。
- `lim.py`、`low.py`、`calls.py`：上限の前後の大きさのプログラムを作る。末尾が `BAD` の版は、読む前にノードを1つ解放する。
- `time.py`、`time_mix.py`：長いプログラムの検査時間。

道具の中のpathは作業時のもの（`/home/user/w`）なので、使う前に直してください。
