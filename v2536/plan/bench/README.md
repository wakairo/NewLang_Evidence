# 仕様変更の実験の箱（段0）

計画は `../PLAN.md`。**本物のAPIとは、まだ一度もつないでいない。** 走らせるのは、オーナーの許可が出てから。

## 要るもの

Docker の動くPC（空き10GB）、Python 3.11以上、NewLang_Compiler のクローン、環境変数 `PANK_PILOT_OPENAI_KEY`。

## 手順

```sh
cd v2536/plan/bench
git -C <NewLang_Compilerの場所> archive 926f45df --prefix=compiler/ | tar -x
docker build -t pank-change .                     # 1回だけ
docker run --rm --network none pank-change python3 /bench/sandbox.py self   # 5件とも「よし」になること
python3 run.py --check                            # 何も送らない
python3 run.py small                              # 段1。15回、3ドルで止まる
python3 run.py main                               # 段2。40回、55ドルで止まる。段1の結果を見て、許可が出てから
```

止めても同じコマンドで続きから。渡すファイルは `~/pank-change.tar.gz`。

## 中身

| ファイル | 役目 |
| --- | --- |
| `items/X/contract.md`、`unit.h` | 契約。両方の組に同じ物を渡す。移行の組には「The change」を渡さない |
| `items/X/c/`、`pank/` | 両方の組の出発点（変更の前） |
| `items/X/public.c` | 公開の試験。ソースは見せず、結果だけを返す |
| `items/X/hidden.c`、`good/` | 隠した試験と、正しい版。モデルには渡さない |
| `sandbox.py` | 組み立て、診断、試験、採点、自分の確認 |
| `inject.py`、`inject.txt` | 人が注入した17個の誤りが、どこで止まるか |
| `run.py`、`prompts/` | モデルとのやりとり。最初の提出、3つに分けた費用、境目の動き、増えた確認を残す |
| `test_run.py` | 偽のサーバーを相手に、3つの組を1回ずつ通す |

- モデルが書いたものは、ネットワークを切った Docker の中だけで組み立てて動かす。鍵は手元の `run.py` だけが読む。
- 題材Aの `make` は、試験の側が知っている並びからページを作り、期待する結果も並びから作る。上流のコードは期待値に使っていない。
- 上流のファイルそのものは入れていない。関数を小さな部品に写し、名前を替えた。だから、上流の周りの複雑さは測らない。
- 2026-12-26 に、この箱を組み立て、`self` と `test_run.py` を通した。箱は 2.6GB。
