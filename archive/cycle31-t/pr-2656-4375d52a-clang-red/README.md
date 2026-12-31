# #2656 先行HEADのClang整形失敗

固定HEAD `4375d52ab04bcd88f852394fa8805aa05f64c6b1`、実main基点 `9f28497f0b37a52d7af1ddf74085bb57521ac3e1`、実checkout `b9028c7f5df96c13418441f3426b62c6907328f9`、tree `4714ca3b5564bbac2d34ec1eaa50e566d021f841`。自然再開 Compiler validation `52893847539` attempt 1 のClangは元ジョブログ上もFull、prefix `[]`。`src/semantic_check.c:145:15` の整形診断で03:44:11 UTCに失敗し、Configure/build/CTestは未実行。 [Clangの元ジョブ](https://github.com/wakairo/NewLang_Compiler/actions/runs/52893847539/job/163752149462)

`ci-observation.json` に固定点、ジョブ状態、修正候補artifactのIDを記録した。`job-log-excerpts.json` にcheckout、scope、prefix、整形診断の元ログ行を保存した。`python3 verify.py .` で保存内容を照合できる。
