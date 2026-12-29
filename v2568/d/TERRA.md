# 第22回の試験D Terra対照

[#2568 の開始](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8171063210) に従い、試験DのPank側を `gpt-6.1-terra` で1系列追加する。固定された4題を各3回、推論 medium、最大60道具・64,000出力トークン。同じ要求、手引き、仕様、道具、隠し試験、コンパイラ `8df83439a403ee516c3917984af3ea309b626d8e` を使う。カードのSHA-256は `717b0cb1da8d00de3f3fbd9c5afc169910cc853fe127ad595ef04546b5013ae4`。

実行条件は [PLAN.md](PLAN.md)。モデル差を見てから対象や合格線を変えず、公開済みのLunaの [結果](RESULT.md) と比較する。C対照の6/7はLunaの別系列で、計画12本のうち5本は未実施。

| Pank系列 | 結果あり／計画 | 検査5回以内に受理 | 隠し試験に全て合格 | 完了分の費用 |
| --- | ---: | ---: | ---: | ---: |
| Luna | 12/12 | 1/12（骨組み） | 0/12 | $0.555 |
| Terra | 0/12 | 未取得 | 未取得 | 未取得 |

`report-terra` は、オーナーの既存Luna結果とTerra結果があれば、初回検査の診断番号（同一番号は各試行で一度）、拒否された検査の次にコードを変えて再検査した回数、要求を満たした完了率、完了分の費用を両系列で出す。初回検査以前の編集、検査を挟まない修正、途切れた試行の費用は再検査数・完了分の費用に入らない。途切れた試行を含む課金上限の管理には共通帳面を使う。

## オーナーの手順

`v2568/d` で実行する。カードと隔離箱をまだ準備していない場合の `setup.sh` は、既存の `~/pank-cards-d` を固定ZIPから作り直す。既存の準備済みカードと箱を使う場合は `plan-terra` から進める。

```bash
bash setup.sh ~/cards-d.zip
python3 run.py plan-terra --cards-archive ~/cards-d.zip
python3 run.py terra --cards-archive ~/cards-d.zip --terra-cap AMOUNT
python3 run.py report-terra
```

送信と費用の設定はオーナーが行う。`AMOUNT` にTerra分の上限（ドル）を設定する。Terraの単価を流す前に確認する。既存の通算18ドル、2026-12-31 JSTまでの期限、共通帳面 `~/pank-ledger.jsonl` を引き継ぐ。期限後はオーナーの新しい裁定を反映してから流す。結果と中断時の再開先は `~/pank-d-terra`、共有用の既定ファイルは `~/pank-d-terra.tar.gz`。試験が完了したら `report-terra` の出力を [#2568](https://github.com/wakairo/NewLang_Compiler/issues/2568) に返す。

Cloudでは `python3 test_terra.py` を架空の4題・12本で確認した。準備、実行入口、結果の分離、帳面、再開と集計の確認で、実カード・API・Terraの結果は未取得。
