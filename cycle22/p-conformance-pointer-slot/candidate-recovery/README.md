# 第22回 Track C/P ポインタ保持場所候補の復元資料

C/Pが検査に使用したコンパイラ差分2コミットを保全する。公開済みのコンパイラ `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` が復元の基点。`pointer-slot-candidates.bundle` のSHA-256は `SHA256SUMS` を参照。Compilerの候補ブランチ、PR、RELEASEの判断はTrack Cが行う。

| 位置付け | コミット | ツリー |
| --- | --- | --- |
| 公開基点 | `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` | `f8bd437951551cc14740572808b235bf7a529897` |
| LLVM Debugの全件試験に使用した固定候補 | `c222b1a9a62d7f00013fcd9ea4a7540673b68c24` | `9ca675006effd5f9bd80b769fea5a3efcd9b8632` |
| 性能比較のための実験版。統合保留 | `d6df8a712c19ec1f976c7786e97aba28cb792a2a` | `0f72d27d282216eec5267d9c55a51831eebb1400` |

2026-12-29 03:45:17 UTCに空のGitリポジトリへGitHubから基点を取得し、bundleから2コミットを復元した。実コミット、ツリー、親子関係、基点との差分を照合した記録を `restore.log` に保存した。

```sh
set -eu
sha256sum -c SHA256SUMS
bundle=$(realpath pointer-slot-candidates.bundle)
restore=$(mktemp -d)
base=fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79
git -C "$restore" init --quiet
git -C "$restore" fetch --no-tags --depth 1 https://github.com/wakairo/NewLang_Compiler.git "$base"
git -C "$restore" bundle verify "$bundle"
git -C "$restore" fetch "$bundle" HEAD
git -C "$restore" log -2 --format='%H %T %s' FETCH_HEAD
git -C "$restore" diff --check "$base" FETCH_HEAD
```
