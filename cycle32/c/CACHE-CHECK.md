# 第32回の作業領域整理

C所有の第31回比較のCBMC配布物は、Dockerfileに固定した `b3721aa541038384d7801ea3aeabbcddc3e8845ac8f1cbff637cf8dec7481ac8` とローカルの配布パッケージのSHA-256が一致した。一時領域に `dpkg-deb -x` で展開し、以前の展開と全35ファイルを `diff -qr --no-dereference` で照合した。初回比較で検出した追加の `newlangc` は過去の実行物を指すシンボリックリンクだった。パッケージ由来の比較から除き、リンクを別パスに移して保全した。既存の取得パッケージ、受領アーカイブ、元の証拠は保持。

削除対象は再生成できる展開ディレクトリ1件（217,088 KiB）。作業領域の空きは 1,854,072 → 2,071,148 KiB、空きinodeは 679,953 → 680,003。 [固定Dockerfile](https://github.com/wakairo/NewLang_Evidence/blob/6d3b7cc70f9556474a78b1b58531ecb8e5fc4a0a/cycle31/c/experiments/assurance-comparison/Dockerfile) · [第31回の証拠復元](https://github.com/wakairo/NewLang_Evidence/tree/6d3b7cc70f9556474a78b1b58531ecb8e5fc4a0a/cycle31/c/ledger/restore-assurance-38abc04)
