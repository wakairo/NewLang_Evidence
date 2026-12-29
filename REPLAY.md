# 独立再現手順

1. archiveの固定commitを取得し、`sha256sum -c MANIFEST.sha256` と `sha256sum -c INPUTS.sha256`。原入力は `inputs/`、事前の予想は `oracle.json` と [Fの予測](https://github.com/wakairo/NewLang_Evidence/blob/e24b9ecb6a576efff42fe08ef8500b18910102f5/cycle25/f-independent-8191005246/predictions.md)。
2. Compilerを固定2版で分離取得する。GCC 14.2.0 / CMake 3.31.10、`cmake -S SOURCE -B BUILD -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 -DNEWLANG_FRONTEND_ONLY=ON`、`cmake --build BUILD --target newlangc`。
3. `python3 -B tools/verify.py COMPILER ARCHIVE OUTPUT ARCHIVE/tools/trace.c GROUP`。GROUPの `ownership` と `domain` は各候補で実施。`baseline` は所有権版でDomain負例を照合。通常・サニタイザは出力先を分け、後者は `--sanitize` を追加。入力前のSHA-256、引数、標準出力・標準エラー、既存と空のC17出力先、生成C・実行順を保存する。
4. `tools/build-observer.py` は、作業ルートに `ownership`、`build-ownership` と `published-observer.patch.gz` がある状態で引数 `ownership` を与える。別オブジェクトの `observer-ownership/newlangc --check INPUT` により、定義試行の `PROBE` が得られる。通常CHECKは元のコンパイラを使う。
5. 原ログは `results/raw-stdout-stderr.tar.gz`、各実行の表は `results/verdicts.tsv` と `results/matrices/*.json.gz`、生成Cは `results/generated-c17.tar.gz`。rawアーカイブには初回オラクル不一致、修正後、監査・observer・試験ドライバー、buildとconfigureの出力を含む。通常実行の再現に外部CIは不要。
