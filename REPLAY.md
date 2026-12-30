# 復元と独立再生

1. 画面に記載したEvidenceの固定SHAを別cloneで取得し、`sha256sum -c MANIFEST.sha256` と `sha256sum -c INPUTS.sha256` を実行する。入力は `inputs/`、事前期待は `oracle.json`。
2. `REVIEW.md` の二つの固定版を別worktreeで取得し、各treeを照合する。GCC 14.2.0、CMake 3.31.10で `cmake -S SOURCE -B BUILD -DCMAKE_C_COMPILER=/usr/bin/gcc-14 -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON`、`cmake --build BUILD --target newlangc`。
3. `python3 -B tools/verify.py COMPILER EVIDENCE SIDE tools/trace.c OUTDIR`。SIDEは基線 `base`、候補 `head`。サニタイザを追加する時は別のOUTDIRと `--san` を使う。生成を拒否する入力は既存出力と未作成先を照合する。
4. build・生出力の束は `results/raw-logs.tar.gz`。各実行の引数・終了値・診断・計測時間は `results/review-*.json.gz`、一覧は `results/verdicts.tsv`。生成Cは `results/generated-c17.tar.gz`。既存試験の生出力は `results/focused-base.log` と `results/focused-head.log`。
