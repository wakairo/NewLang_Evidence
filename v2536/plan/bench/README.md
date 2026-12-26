# 仕様変更の実験の箱（段0）

計画は `../PLAN.md`。**本物のAPIとは、まだ一度もつないでいない。** 走らせるのは、オーナーの許可が出てから。

## 手順（WSLのUbuntu。鍵を入れるのは4から）

要るもの：Docker の動くPC（空き10GB、メモリ16GBを目安）、`git`、Python 3.11以上、OpenAIのAPIの鍵。

```sh
# 1. 取ってくる（COMMIT は #2536 に書いた版）
mkdir ~/pank-box && cd ~/pank-box && git init -q
git remote add origin https://github.com/wakairo/NewLang_Evidence.git
git sparse-checkout set v2536/plan
git fetch -q --depth 1 --filter=blob:none origin COMMIT && git checkout -q FETCH_HEAD
git init -q src && git -C src remote add origin https://github.com/wakairo/NewLang_Compiler.git
git -C src fetch -q --depth 1 origin cafbdc70270fc15d5b23adc52ff404b2e913a62a
git -C src archive FETCH_HEAD --prefix=compiler/ | tar -x -C v2536/plan/bench

# 2. 箱を作る（1回だけ）
cd v2536/plan/bench && docker build -t pank-change .

# 3. 試し流し。鍵なし、0円、外へ何も送らない
docker run --rm --network none pank-change python3 /bench/sandbox.py self   # 5行とも「よし」
python3 test_run.py                                                         # 最後が「全部よし」

# 4. 鍵を入れて、段1（15回、3ドルで止まる）
read -rsp '鍵: ' PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
python3 run.py small
unset PANK_PILOT_OPENAI_KEY
```

止めても（Ctrl+C）同じコマンドで続きから。止めた時までに使った分も、3ドルに数える。渡すファイルは `~/pank-change.tar.gz`。
段2（`python3 run.py main`、40回、55ドルで止まる）は、段1の結果を見て、許可が出てから。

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
- 2026-12-26 に、コンパイラを main `cafbdc70` に替えて箱を組み立て、`self`、注入17個（`inject.txt` と同じ）、`test_run.py` を通した。箱は 2.6GB。
- その時に `run.py` の誤りを2つ直した。普通の利用者（root でない）が流すと、箱の作ったファイルに書けず、すぐ止まった。途中で止めて続けると、止めた回の費用が予算に入らなかった。

## 点検で直した所

題材にも実装にも関わっていない Track M が、契約と隠した試験を点検した（#2536 issuecomment-8088006488、別解は `m2536_bench_review/`）。初めの版（`ed862bc8`）の誤りは次の3つで、どれも段1の前に直した。

| 題材 | 初めの誤り | 直し |
| --- | --- | --- |
| A | 契約に無いこと（かけらの中身、末尾の3バイト）を試験が求め、正しい答えを落とした。逆に、隣り合う空きを断る誤りを通した | 契約に3文を足し、かけらの中身を比べない。隣り合う空きを試験に入れた |
| C | localeで変わる答え（`strcasecmp`、`tolower`）を通した。抜け道はCの組だけにあった。正しいPankの版が、比較をCの側にも書いていた | Latin-1のlocaleで、サニタイザー無しでもう1回流す。比較はPankに1つだけ |
| D | `calloc` で確保した正しい答えを落とした | `calloc` と `realloc` も失敗させる |

B と E は、そのまま。別解は11個で、落とされる正しい答えがほかに無いという証明ではない。
直した箱の中で別解も流した。契約どおりの7個（A、B、Cp、D、D2、D3、E）は通り、契約に反する4個（Aadj、Ap4、C、Ct）は落ちた。
