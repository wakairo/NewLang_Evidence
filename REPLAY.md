# 第26回 Track Fの再現

対象・比較元は `identity.txt` の順に parent SHA・tree、head SHA・tree。指定範囲は [#2136](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8207628991) と [#2557](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8207625398)。独立した一時領域で以下を実行する。CMake 3.31.10、GCC 14.2.0、GNU ld の wrap、Python 3 を用いる。

```sh
set -eu
ev=$(pwd)
sha256sum -c MANIFEST.sha256
sha256sum -c INPUTS.sha256
base=$(sed -n 1p identity.txt)
head=$(sed -n 3p identity.txt)
mkdir replay
cd replay
git init compiler
git -C compiler remote add origin https://github.com/wakairo/NewLang_Compiler.git
git -C compiler fetch --no-tags --depth=2 origin "$head"
test "$(git -C compiler rev-parse "$head^")" = "$base"
for side in base head; do
  if test "$side" = base; then sha=$base; tree=$(sed -n 2p "$ev/identity.txt")
  else sha=$head; tree=$(sed -n 4p "$ev/identity.txt")
  fi
  test "$(git -C compiler rev-parse "$sha^{tree}")" = "$tree"
  git -C compiler worktree add --detach "$PWD/$side" "$sha"
  CC=gcc-14 cmake -S "$side" -B "build-$side" -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON
  cmake --build "build-$side" --target newlangc --parallel 2
  LC_ALL=C python3 -B "$ev/tools/verify.py" "build-$side/newlangc" "$ev" "$side" "$ev/tools/trace.c" "run-$side"
  python3 -B "$side/tests/p2557/holding.py" "$PWD/build-$side/newlangc" gcc-14 none
done
LC_ALL=C python3 -B "$ev/tools/verify.py" build-head/newlangc "$ev" head "$ev/tools/trace.c" run-san --san
for side in base head san; do
  gzip -dc "$ev/results/run-$side.json.gz" > "archived-$side.json"
  python3 -B "$ev/tools/compare.py" "archived-$side.json" "run-$side/matrix.json"
done
```

`results/verdicts.tsv` は両入口の終了値と先頭診断、出力保全、実行数を収録。JSONに引数・経過時間・生成CのSHA-256を収録。既存出力の内容・inode・mtime、元から存在しないパスの不生成も照合する。原ログと生成Cを圧縮保存した。`results/public-blobs.tsv` は公開原本4本を Evidence の固定Git blobと照合した結果。

`match` は事前予測との一致。候補の `actual-runtime-unknown` は、予測した両入口の拒否に対してCHECKのみ終了0になる。再現比較はこの観測自体を照合する。初回・第2回のJSONとログも固定し、入力・予測の変更点はこのアーカイブの親コミットに保存した。
