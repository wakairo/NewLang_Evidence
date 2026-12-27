# 試験BとC の道具（NewLang_Compiler #2568）

計画は `PLAN.md`。もとは `v2559/newdev/bench`（変えていない）。**本物のAPIとは、まだつないでいない。流せるのは、要求が届いて、M の点検が済んでから。**

変えた所：試験Aと同じ通算の帳面（`../wallet.py`）、全部の組の段0を先に流して、組み立たなければ止まる、点検役が契約ごとに答える、コンパイラは試験Aと別の版（`PLAN.md` の4）、手引きと仕様書の固定版。

```sh
mkdir -p compiler && git -C COMPILER archive ba1dbf775b7ebec2b20dac95fcc447477701c817 | tar -x -C compiler   # COMPILER は newlang_compiler の clone
docker build -t pank-b .                                                       # 試験Aの箱 pank-a の上に作る
docker run --rm --network none -v "$PWD":/bench:ro pank-b python3 /bench/self.py
python3 test_run.py                                                            # 偽のAIで、CとPankの5段を最後まで。約7分
python3 run.py                                                                 # 何も送らず、回数、足りない物、帳面を見る
python3 cards.py cards-reviewed.zip                                            # 要求の版と試験を、中身を見せずに確かめる。約10分
python3 run.py b --cards ~/pank-cards                                                   # 流す（オーナーだけ）
```

| ファイル | 役目 |
| --- | --- |
| `REQUEST.md` | 要求を書く外のAIに、そのまま貼る文 |
| `cards.py` | 要求のファイルを開き、`check_card.py` を流して「よし」「だめ」だけを出す |
| `check_card.py` | 届いた要求を、中身を画面に出さずに確かめる。M が流す |
| `promises.tsv` | どの題材にもある重要な契約8つ |
| `GUIDE.md` | 固定したPankの手引き |
| `cards/shelf/` | 練習用。本番には使わない |

残りの役目は `v2559/newdev/bench/README.md` と同じ。
