# 第30回 #2651 独立Fの復元

基線・候補・観測用コピーは別々にビルドする。GCC 14.2、CMake 3.31系、Python 3、GNU ld、Clang 19.1.7を使用した。CMake・ClangがPATHにない場合は `CMAKE`・`CLANG` にパスを設定する。Debian trixieでclang-19をシステムに入れない場合は、同じ版の `clang-19`、`libclang-cpp19`、`libclang-common-19-dev` を専用ディレクトリに展開し、同ディレクトリの `usr/lib/x86_64-linux-gnu` を `LD_LIBRARY_PATH` に追加する。

```sh
git init f30-2651-evidence
git -C f30-2651-evidence remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f30-2651-evidence fetch --no-tags --depth=1 origin refs/heads/archive/f2557-cycle30-2651
git -C f30-2651-evidence checkout --detach FETCH_HEAD
cd f30-2651-evidence
sha256sum -c MANIFEST.sha256
gzip -t results/*.gz
bash tools/build-fixed.sh /tmp/f30-2651-build
FULL_CORPUS=1 bash tools/replay.sh /tmp/f30-2651-build /tmp/f30-2651-replayed
```

`results/raw-logs.tar.gz` は固定測定の標準出力・標準エラー・生成C、静的読取りのログ、各ローカルビルドとテストのログを収録する。ネイティブ実体は各手順で再生成できる。時刻と絶対パスを照合から外す。公開台帳の原本・基線期待は公開の固定版から取得し、F派生の4本と入れ子退出の6本を追加した。 [公開台帳](https://github.com/wakairo/NewLang_Evidence/tree/fa11944aa6aa71bedd39295c19b642c9b4d3c5ad/cycle30/c/ledger) · [第30回Fの基線対照](https://github.com/wakairo/NewLang_Evidence/tree/d3b48b3b4f41bc6f559e79f12178be3ddb2876de)
