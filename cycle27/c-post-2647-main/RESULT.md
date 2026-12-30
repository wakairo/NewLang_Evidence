# 第27回の実main Full 成功

固定の実main `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d`、tree `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4`。実mainの両親は先行main `c7881021ab61c7154c15f9a3f8b850da4ad28a8e` と採用候補 `69cc052fc31968c01a4bb8beadd3fb9a7aa6d9f9`。採用前の仮合成で確認したtreeと同じです。 [第27回の締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8212267441) · [採用前のTrack T証拠](https://github.com/wakairo/NewLang_Evidence/tree/203ead3ee63aa15ea6853e676c9c7292c360035b/archive/cycle27-t/pr-2647)

| 実mainの自然push、最新attempt 1 | 必須 | 実ジョブ | 実checkout |
| --- | ---: | ---: | ---: |
| Compiler validation | 7/7 | 13/13 | 9/9 Full |
| Production CHECK＋C17/native | 1/1 | 3/3 | 2/2 Full |
| 計 | 8/8 | 16/16 | 11/11 Full |

必須checkの名前、Actions app 15368、固定SHA、job IDを同じ二つの最新runと照合しました。11枠の原ログにある実checkout、Full、および通常pushでのprefix空配列が一致。ASanの3集約、UBSanとProductionの各集約では、必要全laneの成功と各集約内で同一のpartitionを原ログで照合しました。 [validation 52693925381](https://github.com/wakairo/NewLang_Compiler/actions/runs/52693925381) · [Production 52693925438](https://github.com/wakairo/NewLang_Compiler/actions/runs/52693925438)

GCC、GCC Release、Clangは各1,480件。ASanのa1/a2/a3/a4は369/370/369/369件、UBSanのu1/u2は各737件、Productionのf1/f2は739/740件。すべて成功。保持・p2011・p2468はそれぞれ6構成で合格。GCCとASan a1のCLI全台帳は各3,042入力で終了値と先頭診断が一致。両runの作成から最終job完了までは1,994秒、計15,766 runner秒でした。 [原ログ抜粋・checkの照合](ci-observation.json)

## 照合の再実行

GitHubの両runの最新attemptを確認し、実mainのcommit・ruleset・最新checksと合わせて保存します。この固定実行ではattemptが両方とも1です。以下をファイルのあるディレクトリで実行します。

```bash
for run in 52693925381 52693925438
do
    gh api "repos/wakairo/NewLang_Compiler/actions/runs/$run" > "run-$run.json"
    gh api --method GET "repos/wakairo/NewLang_Compiler/actions/runs/$run/attempts/1/jobs" -f per_page=100 > "jobs-$run.json"
    gh api "repos/wakairo/NewLang_Compiler/actions/runs/$run/attempts/1/logs" > "$run.zip"
done
gh api --method GET repos/wakairo/NewLang_Compiler/commits/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/check-runs -f filter=latest -f per_page=100 > checks.json
gh api repos/wakairo/NewLang_Compiler/rules/branches/main > rules.json
gh api repos/wakairo/NewLang_Compiler/git/commits/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d > checkout.json
python3 verify.py . ci-replayed.json
```
