# 第22回の公開回帰計測

基線は Compiler `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`。`inputs.json` にソースと測定器の固定commit、LISTのSHA-256、コンパイラのSHA-256、構成、負荷の観測を記録した。基線と候補は同じ GCC 14.2 Release frontend-only の構成で測る。

公開集合は第21回の43,269本と、公開済みR原本40本。Tの正常、本来の拒否、機械的に切った編集途中、上限対照、固定集合を分ける。編集途中の受理と真正の誤受理は、それぞれのoracleに従って集計する。R40は正常・変更後20本と本来の拒否20本で、原本の再展開が40本とも公開済みの `.nl` と一致した。独立オラクルの正常20本も成功した。モデルの非公開途中版は今回の分母外。

## 復元

1. `inputs.json` の固定commitから `track-t-memo` の測定器と4つのRアーカイブを取得する。`limits.py` が参照する公開B資料も同ファイルの固定commitに合わせる。
2. `archive/cycle21-sets/five.py sets` で `public-sets`、`archive/cycle20-summary/corpus.py` で `public-corpus` を再生成する。`corpus.py` の作業用checkoutは、`archive/cycle...` より前に `cycle` と数字が連なるパス要素を持たない場所に置く。`inputs.json` のLISTと各行のSHA-256を確認する。
3. R40のcheckoutを `r21` として展開し、`r21-sha256.tsv` の対象ファイルを照合する。`tools/mk.py` は `src` から測定入力を再展開する。`tools/selfcheck.py` は正常・変更後の期待値を照合する。
4. `measure-public.py` を `r21`、`public-sets`、`public-corpus` と同じ親ディレクトリに置く。基線と候補のコマンドは、同じビルド設定、入力、worker数を使う。

```sh
python3 measure-public.py /path/to/newlangc r40 results/r40.jsonl --native --jobs 1
python3 measure-public.py /path/to/newlangc public results/public.jsonl --jobs 2
python3 summarize-public.py results/candidate.jsonl --baseline results/baseline.jsonl
```

局所候補を先に見るときはR40に続けて、次の入口で固定の編集途中1,420本を測る。`baseline-editing.jsonl.gz` は全件実行で既に観測した同じ1,420本の行で、固定LISTのキーとSHA-256がすべて一致する。`measure-with-editing.py` の計測本体は全件用と共通で、追加の `editing` 指定が対象行を絞る。

```sh
python3 measure-with-editing.py /path/to/newlangc editing results/editing.jsonl --jobs 2
```

## 読み方

- 各入力について `--check` とC生成を実行し、合否、終了状態、先頭診断・先頭エラー、wall秒、CPU秒、最大RSSを個別に記録する。普通の実行入口には `--emit-c17-to`、Cとの接続形には前回の `same.py` と同じ `--emit-c-library` を使う。入口の宣言がない定義だけの入力も、出力入口との食い違いを読む際に識別できる。
- C生成後のnative照合は、R40の正常・変更後と固定oracleが示す実行可能な入力で行う。GCC 14でstrict C17として組み立て、原本のassertと確保・解放数を確認する。
- `resource`、`timeout`、`signal`、`abnormal` を個別に集計する。両版が同じ分類を返した行を時間比較の対象とし、長い題材は負荷の少ない時に別計測する。
- 入力は固定LISTと `r21-sha256.tsv` で照合する。この保存に含む計測資料のパス・サイズ・SHA-256は `SHA256SUMS.tsv` で照合する。
