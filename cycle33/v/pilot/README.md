# パイロット2：C/Pank 同等保証の比較（1組）

同じ要求を、同じモデルが、CとPankで作り、保証し、変更します。設計の要点は [DESIGN.md](../DESIGN.md) 、前回からの変更点は [PILOT-02-CHANGES.md](../PILOT-02-CHANGES.md) 。

## 流し方

要る物は、Linux（WSLのUbuntu 24.04など、amd64）、Docker、Git、Python 3.12以上、空き容量 約12 GB、メモリ 8 GB以上（4 GBの箱を2つ同時に使います）、APIキーです。

```bash
git init -q pank-pilot2 && cd pank-pilot2
git fetch -q --depth 1 --filter=blob:none https://github.com/wakairo/NewLang_Evidence.git COMMIT
git checkout -q FETCH_HEAD -- cycle33/v/pilot
```

`COMMIT` は、配られた40文字に替えてください。鍵を環境変数に入れて、1つのコマンドで流します。

```bash
read -rs PANK_PILOT_OPENAI_KEY && export PANK_PILOT_OPENAI_KEY
python3 cycle33/v/pilot/run.py
```

- 初回だけ、道具の箱を作ります。続けて、そのまま実行へ進みます。
- CとPankを同時に進めます。どちらも、段階1（初版）の次に、段階2（変更）です。
- 終わると、いまの場所に `pilot-result.tar.gz` ができます。**渡す物は、これだけです。** どこへもpushしません。
- 止まっても、止めても（Ctrl+C）、同じコマンドで続きから始まります。その時も、そこまでの `pilot-result.tar.gz` ができます。
- 先に道だけを確かめたい時は、`python3 cycle33/v/pilot/run.py --mock` です。鍵も費用も要りません（箱ができた後は1分ほど）。

## 費用

[config.json](config.json) の1つに、モデル、単価、上限があります。1段階 $1.00、4段階で最大 $4.00 です。送る前に最大額を見積もり、上限を超えうる時は送りません。答えを受け取れなかった呼出しは、最大額で掛かったと数えます。費用は、この実行の中だけで数えます。`last_request` を過ぎると、新しい呼出しは送りません。

## 止まり方

段階が終わるのは、AIの「達成した」という宣言が受け付けられた時と、予算に次の呼出しが入らなくなった時だけです。宣言の時は、AIが根拠に挙げた証明を流し直し、1つでも通らなければ受け付けません（最長30分。APIの費用は掛かりません）。受け付けない宣言には、理由を返して続けさせます。検査に通ったことや、進展が無いことでは止めません。

## 中身

| 場所 | 何か |
| --- | --- |
| `PROMPT.md`、`TASK.md`、`CHANGE.md` | AIへ渡す文。`CHANGE.md`（変更の要求）は、段階2で初めて見せる |
| `GUIDE-c.md`、`GUIDE-pank.md` | 言語ごとの短い手引き。例は全部、箱の道具で確かめてある |
| `pank/` | 使うPankの版（`COMMIT`）、コンパイラのソース、仕様書 |
| `box/` | 道具の箱。Frama-C 33（WP、Eva）、CBMC、Why3、Z3、Alt-Ergo、GCC 14、Pank |
| `oracle.py` | 初版85、変更後100の例と、正しい答え。AIの箱には、見せる例だけを入れる |
| `score.py` | 採点。受け取った後の別の作業で、実行には要らない |
| `test_kit.py` | 鍵なしの試験（約2分） |
| `vendor.sh` | 使うPankの版を替える時の道具 |

`pilot-result.tar.gz` には、`REPORT.md`（止まった理由、費用、保証の項目ごとの道具の回数と答え、残り）、AIの全部の応答、道具の記録、書き手のファイルの全部の版が入ります。鍵と、暗号化された推論は入りません。
