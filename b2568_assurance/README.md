# 保証の情報を機械が読める形で出す試作（#2568、Track B、第21回、2026-12-28）

```
python3 assurance.py --contracts check --commit SHA --base OLD.nl --out new.json NEWLANGC WORKDIR NEW.nl
python3 brief.py new.json        # 同じ中身を短い文で
```

- `assurance.py`：コンパイラ（main `8df83439`）の `--check` と `--audit-summaries` だけを使う。コンパイラは変えない。何も動かさない。形は `assurance.py` の頭と #2568 のTrack Bのコメント。`WORKDIR` に答えを覚えるので、同じ版をもう一度聞くと速い。`b2596_uses/` の道具を使う。
- `brief.py`：JSONを短い文にする。JSONに無い事は書かない。
- `example/`：題材の外の小さい例。`new.nl` は、長さ0の確かめを1行消した版。`new.check` は、Cの側の約束（`*.promises.h`）も変わった時。`setting` は、文を変えずに `check` から `assume` へ変えた時。
- `results/shelf-*.json`：第20回のV（`v2568/audit20/sealed/items`、答えは公開ずみ）の、欠陥を入れた版。前の版は `v2568/same/base/shelf.nl`。

決め方：
- 前提の `assert` は、残り全部で検査し直しながら1つずつ外して決める。最後に、残した前提だけのプログラム全体をもう一度検査する（`checked_with_only_the_premises`）。
- 「示せた」 `assert` は、その場所か、全部の呼ぶ所で、コンパイラが示せた物。最初に偽になる `assert` は、示せた物ではありえない。だから、示すのに頼った、示せない `assert` へ置き換えて数える。
- `expired` は、文が同じでも、それより前に動く関数が変わった時に付ける。広めに付くので、隣が変わった物（`changed_next_to_it`）を分けて出す。

- 前の版は、今のコンパイラで調べ直す。`--base-record` を渡して、版、コンパイラ、設定のどれかが違えば、`change` は `unknown` にする。Cの側の約束は、`--header` のファイルが同じかどうかだけを見る。
- `seconds` は、前の答えを使った時（`answers_of_an_earlier_run_used`）は短く出る。

`unchecked ref_from_ptr`（PR 2622 から、呼ぶ側が正しさを示せなくても通る）：生成Cの先頭の記録を読み、約束に頼る呼出しを持つ関数も `author` に数える。全部の呼出しでコンパイラが示せた物は `static`（`assert` を全部消しても示せる時だけ）。記録を出さないコンパイラや、Cを出せないプログラムでは、`unchecked` に届く関数を全部 `author` にして、`unknown` にも書く。`unchecked extern(c)` は記録に出ないので、直接呼ぶ関数だけに印が付く。

限界：
- 関数の中のどの操作がどの前提に頼るかは分けない。前提が1つでもあれば、その関数の範囲、算術などは全部同じ印になる。
- 操作の数（`operations`）は字を数えた物で、コンパイラが数えた物ではない。
- 欠陥があるかは言わない。正常な変更と欠陥のある変更で、同じ中身になりうる。
- Fの審査はまだ。
