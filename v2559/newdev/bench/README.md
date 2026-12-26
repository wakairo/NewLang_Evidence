# 新規開発の比較の道具

計画は `../PLAN.md`。 **本物のAPIとは、まだ一度もつないでいない。** 流すのは、オーナーの許可が出てから。通信、予算、鍵の扱いは `v2536/plan/bench/run.py` の物をそのまま使う。

## 確かめ方（鍵なし、0円、外へ何も送らない）

```sh
# このディレクトリで。COMPILER は、実験に使う版の newlang_compiler の clone
mkdir -p compiler && git -C COMPILER archive 56c8f0607c5c0cd19a53a72749c784f874a6c010 | tar -x -C compiler
docker build -t pank-new .
docker run --rm --network none -v "$PWD":/bench:ro pank-new python3 /bench/self.py   # 模型の解、前の段の版、入れた誤り。約5分
python3 test_run.py                                                                  # 偽のAIで、CとPankの5段を最後まで。約6分
python3 run.py                                                                       # 何も送らず、回数と、足りない物を見る
```

## 流す時（許可が出てから）

`python3 run.py trial --cards DIR`。`DIR` は封をした要求の場所。`draw.txt` にくじの順で名前を書く（前から本番、後ろの2枚が試し）。Pankの手引き `GUIDE.md` が無ければ始まらない。結果は `python3 report.py ~/pank-new/trial`。

## 中身

| ファイル | 役目 |
| --- | --- |
| `run.py` | 1本＝作る、関門、点検2人、直す、を変更の数だけくり返す。CとPankの組を1つずつ流し、予算が足りなければ、組のそろった所で止まる |
| `sandbox.py` | ネットワークの無い箱の中の、組み立て、関門、隠した試験、指摘の確かめ、速さ。題材の中身を知らない |
| `drive.c`、`run.h` | どの題材も同じ1つの入口と、その試験。ちょうどの大きさの領域、確保の失敗、解放漏れ、止まった後の続き |
| `report.py` | 数を並べる。良し悪しは決めない |
| `cards/shelf/` | **練習用** の要求と変更4つ、模型（`model.py`）、CとPankの解。本番には使わない |
| `self.py`、`variant.py`、`test_run.py` | 自分の確認 |

## 要求を作る担当が用意する物（1枚に）

`0.md`（要求）、`1.md`から`4.md`（変更）、`model.py`。`model.py` には `run`（正しい答え）、`allowed`（要求が許す入力か）、`public`（渡す例）、`hidden`（隠した試験）、`randoms`（乱数の入力）、`large`（計算量）を書く。答えを計算するのは模型だけなので、試験の答えを手で書かなくてよい。

## 分かっている弱い所

- **関門の「でたらめな入力」は、要求を作った担当の `randoms` を使う。** 隠した試験の乱数と同じ作りなので、ここで落ちる誤りは、点検役まで届かない。両方の組に同じだけ効く。答えの食い違いは、作る役にも見せない。
- `out` は初期化済みとして渡す（`run.h`）。Pankの入口の約束に合わせた。Cでは要らない約束で、Pankに少し有利。
- 残った誤りの列は、落ちた試験の名前の数。誤りの数は、人が読んでまとめる。
- 正しいCにも静的解析の警告が1件出る（`clang-tidy` の、呼出しをまたぐ誤った警報）。関門は、警告だけでは止めない。
