# 第27回 Track Fの再現手順

対照18本、期待、読取りobserver、生成C、実行・診断の原ログを含む。観測対象は [#2270の固定RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8209786266)。初回から第3回までの行列と標準出力・標準エラーは、最終観測とともに保全した。初期入力はこのGit履歴から取得できる。

Evidenceの固定コミットを取得した別ディレクトリで、GCC 14.2.0、CMake 3.31.10、Python 3、GNU ldのwrapを使う。

```sh
set -eu
git init compiler
git -C compiler remote add origin https://github.com/wakairo/NewLang_Compiler.git
git -C compiler fetch --no-tags --depth=1 origin "$(sed -n '1p' identity.txt)"
git -C compiler checkout --detach FETCH_HEAD
./tools/replay.sh compiler replay-output
```

replay.shはSHA・tree・ファイルハッシュ、名前付きC17の保全、通常・サニタイザの実行、生成Cのハッシュ、読取り観測、既存p2199を照合する。各失敗は `P2507_FAIL` で指定の一回の確保だけに注入する。観測結果の一致判定は実行時間と取得パスを除く。
