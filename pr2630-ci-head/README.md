# Track F #2630 最新HEADの照合

**採用可。** 審査済み `0c37dfa921fb46b129a5527a30c63719168f0b2b`（tree `e195562450c03191ed10649228ffbf0c73ebf5d6`）から `94e8be91308d6ed5e53081be3d53783b27ec96e5`（tree `a8bbd7effde4d5082b8dd3b602319426a3ecf2b0`）への差は `ci/minimum/corpus.tsv` への8行の挿入。全追跡パスのmode・blobを比較し、既存行は順序もバイトも一致、新規8入力のblobも両版で一致した。登録数は3,009→3,017で、最新HEADの追跡 `.nl` 3,017パスとの集合差は0。 [Cの追記](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8177310635) · [先の独立審査](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8177254375)

- Linux x86-64、GCC 14.2.0・CMake 3.31.10・Release frontend-only の既定構成で最新HEADを再ビルド。先の固定版とバイナリのSHA-256 `347544c77e35798bfec10d65d5de298dc40c673097bbe84813f74076dfc6ecd7` が一致した。
- 最新HEADの8本は通常CHECK・標準出力C17・名前付きC17で3受理、5拒否。正例はGCC strict C17 O0/O2で6実行成功。負例は先頭診断一致、既存Cの内容・inode・mtimeと不在の出力先を保全した。リポジトリ既存の全台帳測定でも3,017/3,017。旧審査の所有権22本とraw5本を再実行し、CHECK/C17の合否、診断コード、生成CのSHA-256が一致、正例42実行成功。
- 既存のPR CIは合成マージ `e138a93054c9aa16f7d7259abbfb5fd47761bef4`、親 `7386181f97cbb252187685ee1fa3cb4c44f7aae8` と最新HEAD。CIログのtreeと、取得した合成マージの全パスが最新HEADのtreeと一致した。必須8チェックは全て成功。Compiler validation（PR scope）は13ジョブ成功、GCCとASan a1は各3,017本を再照合。Production CHECK＋C17/native参照（NO LLVM・PARTIAL）も成功。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52468159434) · [Production reference](https://github.com/wakairo/NewLang_Compiler/actions/runs/52468159413)
- 進行中だったTrack Tの非必須実行は全6ジョブ成功。Trial ASanがPR選択747/747と台帳3,017/3,017（CTest 1,038.97秒、台帳43.73秒）で完了。早期GOも成功。 [Track T](https://github.com/wakairo/NewLang_Compiler/actions/runs/52468159430) · [Trial ASan](https://github.com/wakairo/NewLang_Compiler/actions/runs/52468159430/job/162313107890)
- 実マージ `a7d6f11abb83f458a0806242932b3217d4a47478` のtreeと親も照合した。2026-12-29 07:16 UTCの観測で、実mainのpush実行は進行中。ここで完了を確認したのは最新PR HEADに対応するPR実行。 [実main Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52471095219)

## 復元

`verify-catalog.py CHECKOUT FIXED HEAD CI_MERGE` はGitの3コミットとHEAD checkoutから `inventory.json` を再生成する。 `replay-new-entries.py CHECKOUT COMPILER inventory.json OUTDIR` は8本を三入口とnativeで再実行。全台帳は `python3 ci/minimum/corpus.py COMPILER`。先の所有権・raw対照に使った入力と実行器は同じアーカイブの `pr2630` と `pr2630-revised`。 `required-ci.json` と `completed-ci.json` にGitHubの状態、正確な実行IDとログの該当行を保存した。
