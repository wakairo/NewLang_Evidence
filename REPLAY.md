# 第26回 Track F 基線ビルドの再現

[第26回の着手](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8206676797) が指定した固定mainを独立Cloudターミナルで確認した。Compilerの commit `569d7452c85284e4d437b567eda9417f9938abb8` と tree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e` を取得し、detached checkoutで実施する。

Debian 13（x86-64）、GCC 14.2.0、CMake 3.31.10。設定とbuildのコマンドは、作業ルートに `compiler/` を置いて次を使う。

```sh
cmake -S compiler -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=/usr/bin/gcc-14 -DNEWLANG_FRONTEND_ONLY=ON
cmake --build build --target newlangc -j 4
```

`logs/` に実測のbuild、終了コード、build設定とバイナリのハッシュを保存。 `smoke/` の **valid.nl** は `--check` と `--emit-c17-to` を通し、生成CをGCC厳格C17 O2で実行する。 **reject.nl** はCHECKと名前付きC17出力で未定義呼出しの拒否を照合する。名前付き出力には先に番兵を用意し、拒否後に内容が一致するか比較する。実装候補の採否を測る審査は、後続のCによる固定依頼を対象とする。

configureは終了0（2.145秒）、`newlangc` buildも終了0（62.113秒）。修正済みスモークはCHECK、C17生成、ホストC17ビルド、nativeがすべて終了0。負例の両入口は終了3 `P3-UNKNOWN-CALLEE`。名前付き生成の拒否後に既存出力の内容を照合した。

初回スモークはassert内に直接呼出しを書き、`ASSERT-CONDITION-PROFILE` で拒否された。入力と原診断を `smoke-first/` に保管。呼出しを `let` で先に評価する形に修正し、同じビルドで再実行した。
