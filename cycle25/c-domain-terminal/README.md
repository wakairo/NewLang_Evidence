# 単一Domainの直和を受け取る終端の事前検証

実装候補 `cca743ce1484c402ea8707634b84bc17e1992002`、tree `d44eac292e51aab298417cf48c9e91c62f2bc63d`。Track P固定 `198eac465c8f0849a6e3b1505ec7d78330212956` を、値引数の台帳1行を追加した統合基点 `5b3cf74379ea56629636b482c17b61c1b7c23cbb` の上へ移した。P版とC版のtracked fileの相違は、そのCLI台帳行のみ。 [Pの規範照合と固定試験](p/README.md)

GCC14.2 Debug frontend-onlyで組み立てたC版を、GCC14通常とClang23 ASan＋UBSanのholding回帰で検証した。事前に合法と固定された10本を全てCHECK・通常C17で受理し、両CコンパイラのO2で計20 nativeを実行。通常拒否とDeferredの対照2本は、両入口で従来の拒否コード。これらは採用前の手元での局所比較である。 [Mの固定oracle](https://github.com/wakairo/NewLang_Evidence/tree/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2)
