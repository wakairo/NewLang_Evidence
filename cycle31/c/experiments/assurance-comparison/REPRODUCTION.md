# Docker採点環境の再現

[Dockerfile](Dockerfile) が較正と有償実行で使う画像の作り方です。[WSL手順](OWNER-WSL.md) のように、Git上の固定Pankソースをアーカイブし、公式CBMCパッケージと一緒に `tool_inputs` コンテキストで渡します。DockerfileのUbuntuベースdigest、[Pankアーカイブの内容ハッシュ](PANK-SOURCE-TAR.sha256)、CBMCパッケージのSHA-256を照合できます。

較正時の [画像ID](calibration/image-id.txt)、[APTパッケージ版](calibration/packages.tsv)、[ツール指紋](calibration/tool-fingerprints.txt) を記録しています。Ubuntu配布元のパッケージや画像の生成メタデータが変わると、将来の再ビルドで同一の画像IDが得られない場合があります。再ビルド時にはパッケージ一覧を照合し、手作り参照のCBMC、公開・封印実行、鍵なしの進行・梱包を再確認して、新しい画像IDを実験条件に紐付けます。承認済みの第31回では、較正した [固定画像ID](AUTHORIZED-RUN.json) を実行時に照合します。

## 第31回の配布画像をWSLで読み込んだとき

配布archiveのOCI indexが参照する manifest は `sha256:a7786c4dd8bcab55cdeb268e52536a25351b2c9e5c69687a0a7208201e01df21`。manifestが参照する config は較正時の `sha256:46524007cc628ee718994cf60514b35394a247507fe9e41b5ac765f874b4a972`。Dockerの保存方式によって実行時に認識するIDが異なる。

[WSL再開用の補助プログラム](resume-wsl-image.py) は、配布archive全体、manifestとconfigの対応、採点プロセスが取得する画像のプラットフォームと全レイヤー、元の課題・承認書・封印を照合する。鍵なしでCとPankの手作り参照を採点した後、必要な場合は同じ画像のもう一方のIDを既存状態に記録する。元の承認書、承認額・期限、採点器、候補、応答、通算台帳を保持し、既存のブローカーで続きから実行する。`--check-only` は照合と非課金の採点までで終了する。
