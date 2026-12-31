# Docker採点環境の再現

[Dockerfile](Dockerfile) が較正と有償実行で使う画像の作り方です。[WSL手順](OWNER-WSL.md) のように、Git上の固定Pankソースをアーカイブし、公式CBMCパッケージと一緒に `tool_inputs` コンテキストで渡します。DockerfileのUbuntuベースdigest、[Pankアーカイブの内容ハッシュ](PANK-SOURCE-TAR.sha256)、CBMCパッケージのSHA-256を照合できます。

較正時の [画像ID](calibration/image-id.txt)、[APTパッケージ版](calibration/packages.tsv)、[ツール指紋](calibration/tool-fingerprints.txt) を記録しています。Ubuntu配布元のパッケージや画像の生成メタデータが変わると、将来の再ビルドで同一の画像IDが得られない場合があります。再ビルド時にはパッケージ一覧を照合し、手作り参照のCBMC、公開・封印実行、鍵なしの進行・梱包を再確認して、新しい画像IDを実験条件に紐付けます。承認済みの第31回では、較正した [固定画像ID](AUTHORIZED-RUN.json) を実行時に照合します。
