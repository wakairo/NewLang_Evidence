# 関数の要約の段Aで比べる集合（#2596、Track T、2026-12-28）

基点は main `64ecc574`。候補を見る前に固定した。

| 物 | 中身 |
|---|---|
| `corpus.py` | 41,357本を1つのフォルダに書き出す。`LIST.tsv`（組、番号、sha256、呼出しの有無）も作る。`LIST.tsv` の sha256 は `c2db4d2d4caebc17089be2e70d0b71ca4fcee09f6b1868061ae7e4d3085d41a5` |
| `BASE-64ecc574.tsv.gz` | mainの合否、停止コード、秒数。割合の分母はこれで固定する |
| `cover.py` | 失う数、新しく通る数、時間、本体を1度も開かずに通る割合を、組ごとに出す |
| `refs.py` | 持ち主を含むstructの `ref` を渡し合う乱数。正解（書く欄、入れ替える配列）つき。小さい物は約85行、`--big` は約300行 |
| `uncalled.py` | 入口を無くした41,357本。定義の検査だけで合否が決まる。要約だけで通る割合も出す（`results/aa36b054`） |
| `effects.py` | 候補が記録した効果を、正解と突き合わせる。形は中の説明 |
| `audit.py` | `--audit-summaries`（PR 2602）の要約を、実行の結果と突き合わせる。効果と、結果の関係 |
| `nearlimit.py` | 仕事の上限の近くまで働く関数の乱数。要約のための仕事が上限に数えられる欠陥を見つける（`aa36b054` では67本中67本。`results/85f344d7`） |
| `SEEDS-used-bac820e9.json` | 取り置いていた種。使ったので公開 |
| `SEALED.txt` | 担当に見せない乱数の種の sha256 |

```
python3 corpus.py C MAIN R18 R19          # MAIN は 64ecc574 の checkout。R18、R19 は Evidence の 8465a196、829ee63b を展開した物
python3 cover.py run NEWLANGC C BASE-64ecc574.tsv.gz OUT.tsv --env "..." --closed "..." --count SUMMARY-WRONG
python3 refs.py NEWLANGC 1 4000           # 生成Cも動かす。GCC 14 を PATH の先頭に置く
python3 effects.py NEWLANGC 1 4000 --env "..."
```

割合の決まり: 分母は、mainが通し、`main` 以外の関数がPankから呼ばれるか `export(c)` でCから呼ばれる物。Cの関数（`extern(c)`）だけを呼ぶ物は入れない（開く本体が無い）。分子は、呼ぶ先の本体を開くことを禁じた版が通す物。この決まりで、第18回の試作（`p2567/contracts`）の 5,308/7,408、5/8、0/3 が同じに出る。

`refs.py` の印: `stale` は、呼ぶ先が変えた物に、呼んだ後も頼る所の数。`stale` が無いプログラムは、mainが全部通す（通らなければ失う受理）。

含まない物: 同じstructを2つの引数に渡す形、持ち主の移動や返却、関数の結果の数の関係に頼る形、再帰。前の3つは `public`、`triples`、`repository` に、再帰は `recursive`、`mix`、`r18-good`、`r19-good` にある。
