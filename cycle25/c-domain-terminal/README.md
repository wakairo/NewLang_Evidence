# 単一Domainの直和を受け取る終端の事前検証

実装候補 `cca743ce1484c402ea8707634b84bc17e1992002`、tree `d44eac292e51aab298417cf48c9e91c62f2bc63d`。Track P固定 `198eac465c8f0849a6e3b1505ec7d78330212956` を、値引数の台帳1行を追加した統合基点 `5b3cf74379ea56629636b482c17b61c1b7c23cbb` の上へ移した。P版とC版のtracked fileの相違は、そのCLI台帳行のみ。 [Pの規範照合と固定試験](p/README.md)

GCC14.2 Debug frontend-onlyで組み立てたC版を、GCC14通常とClang23 ASan＋UBSanのholding回帰で検証した。事前に合法と固定された10本を全てCHECK・通常C17で受理し、両CコンパイラのO2で計20 nativeを実行。通常拒否とDeferredの対照2本は、両入口で従来の拒否コード。これらは採用前の手元での局所比較である。 [Mの固定oracle](https://github.com/wakairo/NewLang_Evidence/tree/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2)

同一sourceに本体参照の観測器を適用した比較では、合法10本のうち7本が要約で完結、3本が本体を参照した。 `sealed_carry` は定義照合と実variantの操作のため本体を使う。通常・観測の終了値は合法入力と2対照ですべて一致。 [観測patch](https://github.com/wakairo/NewLang_Evidence/blob/21a5384f0f6f77146ab573cf5ac21be743325583/cycle24/track-p/measurement/published-observer.patch.gz)

保存した `domain-terminal.bundle` は、公開済みの審査用Compiler branch `cycle25/review-ownership-integration` の `5bca166c4cddc64d53c780bc1cdaad7722109ae0` から、追加候補 `b9575be3a15a33a664e8d3190246cafc4bed8dac`（tree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e`）を復元できる小分けのGit履歴。別の新規HTTPS bare cloneで `git bundle verify` とfetchを実行し、headとtreeを照合した。bundleのrefは `refs/heads/cycle25-domain-terminal-adoption-lab`。 [復元元の固定基点](https://github.com/wakairo/NewLang_Compiler/tree/5bca166c4cddc64d53c780bc1cdaad7722109ae0)
