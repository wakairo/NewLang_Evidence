# #2656 先行HEADのProductionテスト期待値の失敗

固定HEAD `4375d52ab04bcd88f852394fa8805aa05f64c6b1`、実main基点 `9f28497f0b37a52d7af1ddf74085bb57521ac3e1`、実checkout `b9028c7f5df96c13418441f3426b62c6907328f9`、tree `4714ca3b5564bbac2d34ec1eaa50e566d021f841`。自然再開run `52893847572` attempt 1 の元ジョブログではFull、prefix `[]`。Production f2は03:44:57 UTCに選択CTestが739成功・1失敗。`p2557_after_calls.integration` の `two bools that are exchanged` がCHECKの終了値3を期待した。実行結果は0で、`UNENTERED-ARM` を報告した。Mは `z=false` の入力を正例、`z=c` とする入力を目的の負例として裁定した。元の診断と採用判断を区別して記録する。 [元ジョブ](https://github.com/wakairo/NewLang_Compiler/actions/runs/52893847572/job/163752149020)

`ci-observation.json` に固定点とジョブ状態を記録した。`job-log-excerpts.json` にcheckout、scope、prefix、診断の元ログ行を保存した。`python3 verify.py .` で保存内容を照合できる。
