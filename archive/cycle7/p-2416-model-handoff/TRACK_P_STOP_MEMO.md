# Track P モデル切り替え時点

2026-12-24 02:31:04 UTC に、既に開始していた GCC 全件回帰の CTest に SIGINT を送った。CTest は終了コード 130。起動した 200 件のうち記録に結果がある 197 件はすべて成功。残る 3 件の開始と未完走を含む生ログを保全した。CTest と子の実行プロセスは終了した。

- 候補 `72a004b4eddba18a4d42a38ae726e4489d070d25`、tree `06df061226022df7b36ff8b3bebbe0dc88e089bb`、親 `d7978e5e9dbe1a1eb3da3695f0b33b23ad3c9c90`。作業場所 `/workspace/scratch/cycle7-p-remaining-affine` は clean。
- `d7978e5e` は固定 E4b `cef6d5b7888f9e1e85285b70bf46e845fa95aab7` と同じ tree。実 main `8b52bf68245183f78925d92160229515ab632514` を親に持つ。cef6 の作業場所は別に保存済み。
- E1b の共有 `allocated-option` の型欄を carrier の判定に使い、実型・確保順・解放は各 `try_allocate_one<T>()` の証拠に従う。固定候補の公開 S1x / S2x は CHECK と C17 に到達。C は公開7例と同サイズ別型1対照で GCC・Clang O0/O2 の128観測を検証済み。
- 固定バイナリは `build-gcc/newlangc`。GCC 14.2 Debug、LLVM 23.1.3。重点登録 12/12、32.89秒。全件は既存 T991 合成対照2件を含む同順の 1,710 登録。`compiler.sha256`、`host-versions.log`、`test-list.json`、`targeted-gcc.log`、`full-ctest.log`、`timing.log` と `stop-processes.log` を参照。
- 停止時点の CTest 詳細とチェックポイントを `LastTest.interrupted.log` と `CTestCheckpoint.interrupted.txt` に保存した。`stop-local.sha256` でローカル保存先を照合できる。

再開後は固定候補とバイナリを確認し、同構成の新しい出力で全 1,710 件を完走させる。現ビルドを再利用する場合は `p1227_oom` 等の生成物を先に退避し、旧ログは保持する。続けて追跡入力 2,401 件の比較と、未実施の固定候補の Clang ASan/UBSan 対照を検証する。Evidence への追記公開と HTTPS 復元確認は再開後に行う。
