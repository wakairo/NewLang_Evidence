# 固定証跡の復元

このブランチの完全SHAを取得し、試料と全ファイルのハッシュを確認する。

```sh
git init track-f-release
git -C track-f-release remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C track-f-release fetch --no-tags --depth=1 origin refs/heads/archive/f2557-cycle27-final-owner
git -C track-f-release checkout --detach FETCH_HEAD
cd track-f-release
sha256sum -c INPUTS.sha256
sha256sum -c MANIFEST.sha256
gzip -t results/*.gz
```

GCC 14とCMake 3.31系が利用できる独立端末で実行する。 `CMAKE` には必要に応じてCMakeの絶対パスを指定する。固定版ごとにGit SHA・tree・審査の親を検証してからフロントエンドをビルドする。

```sh
bash tools/build-fixed.sh /tmp/cycle27-f-built
bash tools/replay.sh /tmp/cycle27-f-built /tmp/cycle27-f-replay
```

`matrix.tsv` は入口ごとの先頭診断、時間、拒否時の出力保全、native件数を一覧にする。JSONには実行別の期待値・argv・トレース・生成CのSHA-256を含む。復元照合では時刻と絶対パスを除いた値、C17のバイト列、strict C17とsanitizerのnative観測を比較する。旧原本のassert停止も終了値・stdout・stderrを再照合する。

初回凍結と追加対照は別コミットに固定した。 `groups/`、`followup/` の `oracle.json` が試料・期待を結び付ける。初回に対象外のassert構文制約・ループ精度境界に当たった結果を残し、追加で対象を通るケースを計測した。 `raw-logs.tar.gz` にはコンパイラのstdout/stderr、ビルド、変更差分、holdingの終了値、元原本の実行を収録した。
