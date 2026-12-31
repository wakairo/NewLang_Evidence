# 第31回 CのEvidence復元記録

CはGitHub HTTPSの `refs/heads/archive/cycle31-c` から、既存cloneのobjectsやalternatesを使わず、新しい深さ1のcloneに `cycle31/c` を取得した。固定commitは `ec1fc4b99d70dd32664d12b7b5bf96c836e62ff2`、treeは `b8059b266ca2668823b3dbdc59f222d3525b270c`。実体のパス・サイズ・SHA-256を元の固定ツリーと照合し、143ファイル、3,676,307 bytes全件が一致。照合に0.124秒。 [保存元](https://github.com/wakairo/NewLang_Evidence/tree/ec1fc4b99d70dd32664d12b7b5bf96c836e62ff2/cycle31/c)

[全件一覧](manifest.tsv) はSHA-256、サイズ、パスの順で、一覧自体のSHA-256は `facf8d742bd7b563144cb5750a2c2e52d50d58c7e24bbe37d45965000d725add`。今回整理するのは全件照合専用の一時clone（実測5.3 MiB）。
