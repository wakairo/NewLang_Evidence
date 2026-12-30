# 第28回 #2270 証跡の復元

```sh
git init f28-carrier
git -C f28-carrier remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f28-carrier fetch --no-tags --depth=1 origin refs/heads/archive/f2270-cycle28-carrier
git -C f28-carrier checkout --detach FETCH_HEAD
cd f28-carrier
sha256sum -c INPUTS.sha256
sha256sum -c MANIFEST.sha256
gzip -t results/*.gz
bash tools/build-fixed.sh /tmp/f28-carrier-builds
bash tools/replay.sh /tmp/f28-carrier-builds /tmp/f28-carrier-replay
```

GCC 14とCMake 3.31系を使用する。必要なら `CMAKE` で実行ファイルの絶対パスを指定できる。通常、読取り、検査一箇所を欠く試験専用の3版を固定mainからビルドする。判定表、公開履歴、厳格C17 O0/O2とsanitizerの実行は、時刻・作業パスを除いて保存結果と照合する。
