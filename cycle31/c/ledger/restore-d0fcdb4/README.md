# 第31回 Cの追加Evidence復元

GitHub HTTPSの `refs/heads/archive/cycle31-c` から、元のcloneやobjects、alternatesを流用せず、新規cloneに `cycle31/c` の全実体を取得した。元の固定commitとtreeに対し、実パス集合・件数・合計bytes・各サイズ・各SHA-256を照合。171ファイル、3,774,049 bytes全件一致。結果と全件一覧を保存し、検証用一時clone（5,584 KiB）を整理する。 [結果](result.json) · [全件一覧](manifest.tsv)
