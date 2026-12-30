# 副線2の保存・別プロセス受信と現行ABIの対照

[共通意味論](../CONDITIONAL-FACTS.md) の「条件に対応した現在のowner、長さ、途中効果」をgrowの三退出に限定して保存した。producerは現行コンパイラーの抽出器ではなく、[本体付きの対照](../fixtures/README.md) で検査したモデルを分離する試作。保存した関係が別の本体にも成立するという証拠は、現在のdigest検査からは得られない。

## 本体のない別プロセスで判定

固定した [射影](fixture.summary.json) は、More（新しいowner・要求長・旧owner終了）、Same（同じ旧owner・旧長・失敗確保）、Enough（同じ旧owner・旧長・確保無し）を持つ。関係は元となる実引数の位置と返却時のタグへ相対化した。受信器に渡すtag・実rootの識別・照合した現在世代・貸出などは架空の呼出し側の既証明状態。利用者が渡した主張を通常コンパイラーの証明に昇格させる入口は作っていない。バイト列と本体およびABIの固定値は別の信頼済み記録として与える。本体を読まずにその記録との一致を照合できる。

producerの別プロセスが書いたartifactを、送信側のソースもproducerも置かないディレクトリでPythonの別プロセスが読み込んだ。[20対照](receiver.tsv) は以下に一致した。

| 観測 | 件数 |
| --- | ---: |
| 現在の実ownerの長さから合法添字を証明 | 3 |
| 確保失敗／不要の旧領域に新側専用の添字を使う判定を否決 | 2 |
| 条件・依存・効果の不足で不明に戻したもの | 12 |
| 固定値またはABI不一致でartifactを退けたもの | 3 |

不明の内訳は、以前のowner世代、別の結果のtag、別の結果のowner、終了貸出、別貸出scope、未証明の別名前提、旧owner生存性不一致、新しいはずの元が旧元、未確認tag、効果欠落、退出全体の欠落、長さ関係欠落。欠落を試す3件は、試験で固定SHAを振り直しても意味の不足を拒めることを確認した。これは改変版を信頼する運用を認めるための操作ではない。成功1件のreadをstraceで確認し、Pank本体ファイルをopenしていないことを確認した。 [openatのプロジェクト内の抜粋](receiver-openat.txt)

## 大きさ

UTF-8のcompact JSONで、末尾改行、相対的なABI・定義の識別、途中効果の完全性の印と、各tag・ownerの関係を含む。外部のpinは別なので表のバイト数に含めない。1 owner×3条件の632バイトは実試料、その他の14点は全行に差を持たせた合成の保存形。15点の測定は [sizes.tsv](sizes.tsv) 。

| owner数 | 3条件 | 5条件 | 9条件 |
| ---: | ---: | ---: | ---: |
| 1 | 632 | 856 | 1,304 |
| 2 | 837 | 1,193 | 1,905 |
| 4 | 1,247 | 1,867 | 3,107 |
| 8 | 2,067 | 3,215 | 5,511 |
| 16 | 3,731 | 5,947 | 10,379 |

条件は一つの閉じた結果partitionの相互排他的な枝。独立した複数のboolの全組合せのコンパイラでの増え方、保持保証の縮約、完全な効果・署名の形式はこのモデル測定の範囲外。

## 通常CHECK・C17・リンクへ接続する位置

| 現行CLIで観測した境界 | 結果 |
| --- | --- |
| Pank callerからgrowの本体だけを除く | 通常CHECKおよびC17生成は3 P3-UNKNOWN-CALLEE。既存の出力を保持。保存要約を通常の宣言解決とsemantic actualへ接続する実装は未着手。 |
| ownedなgrowをそのままexport(c)にする | 普通の§31.1の結果範囲にowner直和が含まれず、CHECKおよびC17生成は3 EXPORT-RESULT。既存の出力を保持。 |
| growの実処理を本体側に置き、数値tagだけexport(c)で返す | 通常CHECKとCライブラリ生成は0。consumer TUは生成ヘッダだけでコンパイルし、後からprovider TUのobjectとリンク。全3条件でtag 2／3／1と割当・解放が一致。 |

意味論としては呼出し解決と同じsignatureを明示し、検査済み要約で前提・結果・効果を同じactualへ適用するところがCHECKの接続点。C17では対応するowner直和、tag、layout、symbol、target ABIを生成側と受信側の検証済み契約に結び付ける必要がある。現行の本体付きC17はgrowを内部static symbolとして出力する。別TUのリンクには、双方で同じtargetの内部ABIを固定する仕組み、または同じ単位内へのリンク時の実体供給が要る。公開C境界でのスカラーtag対照はその限定された実現可能性を示す。本体無しのPank CHECKやowned ABIを経由するnative成功は今後の独立観測。§28.7のDeferred、および§31.1のC ABI公開範囲を変更しない。 [通常ABIの規範](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/docs/reference/NewLang_v0_spec.md#L8502)

## 再実行

Python 3でこのディレクトリから実行する。保存結果は同じ出力名で再現する。C17対照の固定CLIは [通常入口対照](../fixtures/README.md) と同じ SHA-256 を使用。

    replay_dir=$(mktemp -d)
    python3 replay.py "$replay_dir/results"
    diff -u receiver.tsv "$replay_dir/results/receiver.tsv"
    diff -u sizes.tsv "$replay_dir/results/sizes.tsv"
    cmp fixture.summary.json "$replay_dir/results/fixture.summary.json"

    replay_dir=$(mktemp -d)
    newlangc=/path/to/fixed/newlangc
    "$newlangc" --check scalar-boundary.nl
    "$newlangc" --emit-c-library "$replay_dir/grow_api" scalar-boundary.nl
    gcc-14 -std=c17 -pedantic-errors -Wall -Wextra -Werror -O2 -c "$replay_dir/grow_api.c" -o "$replay_dir/provider.o"
    mkdir "$replay_dir/consumer"
    cp "$replay_dir/grow_api.h" caller.c ../fixtures/allocator.c "$replay_dir/consumer/"
    gcc-14 -std=c17 -pedantic-errors -Wall -Wextra -Werror -O2 -c "$replay_dir/consumer/caller.c" -o "$replay_dir/consumer/caller.o"
    gcc-14 -std=c17 -pedantic-errors -Wall -Wextra -Werror -O2 -c "$replay_dir/consumer/allocator.c" -o "$replay_dir/consumer/allocator.o"
    gcc-14 "$replay_dir/consumer/caller.o" "$replay_dir/consumer/allocator.o" "$replay_dir/provider.o" -Wl,--wrap=calloc,--wrap=free -o "$replay_dir/consumer/check"
    PANK_TEST_NEED=1 PANK_TEST_FAIL_SECOND=0 "$replay_dir/consumer/check"
    PANK_TEST_NEED=1 PANK_TEST_FAIL_SECOND=1 "$replay_dir/consumer/check"
    PANK_TEST_NEED=0 PANK_TEST_FAIL_SECOND=0 "$replay_dir/consumer/check"

拒否の再現はbodyless-caller.nlとunsupported-owned-export.nlを同じCHECK／C17生成に渡す。診断は [本体無し](bodyless-caller.check.txt) と [owned公開](unsupported-owned-export.check.txt) 。公式C境界の記録は [成功](scalar-success.native.txt) · [失敗](scalar-failure.native.txt) · [不要](scalar-unneeded.native.txt) 。

## 通常CHECKの内部観測からの接続

a138e84eの読取り専用計装で、評価済みbool、Option MATCHの腕、実payloadの旧・新の対応、長さ、旧ownerの終了を取り出した。既存の保存試作へ射影して、別プロセスで8対照を再現した。現在の所有領域世代・独立した効果証明はこの観測の範囲外。 [接続の実測・再現](compiler-bridge/README.md)
