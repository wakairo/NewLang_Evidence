復元にはGCC 14.2、CMake 3.31、Python 3、GNU ld、Clang 19.1.7を用いる。必要に応じてCMAKEとCLANGにパスを指定する。Debian trixieのClangを隔離配置する場合は、clang-19、libclang-cpp19、libclang-common-19-dev、libclang-rt-19-devを同版で展開し、usr/lib/x86_64-linux-gnuをLD_LIBRARY_PATHに加える。

~~~sh
git init f32-f-evidence
git -C f32-f-evidence remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f32-f-evidence fetch --no-tags --depth=1 origin refs/heads/archive/f2657-cycle32-pre-and-candidates
git -C f32-f-evidence checkout --detach FETCH_HEAD
cd f32-f-evidence
sha256sum -c MANIFEST.sha256
gzip -t results/raw-logs.tar.gz
bash tools/build.sh /tmp/f32-f-build
FULL_PUBLIC=1 bash tools/replay.sh /tmp/f32-f-build /tmp/f32-f-replay
~~~

baseは文書を取り込んだ基線、headは#2659の固定部分候補、candidateは#2660の固定Draft。公開Pのnative計測用スクリプトと原本を固定commitから取り込み、F独自の15対照は実行前にINPUTS.sha256へ固定した。producer-wrong-domainはscope責務の診断が先行し、Domainの目的診断に達していない。producer-explicit-returnは正常tailとの範囲差を観測するための版内正例。

Clang ASanで計装した候補コンパイラは、同じsources/candidateにRelease、frontend-only、NEWLANG_SANITIZER=addressを指定して別ビルドした。logs/checker-asan.tsvに重点9入力×両入口、canonical-asan-compiler.tsvに通常版と同一の公開出口対照を記録する。public/priorは先行Fの固定公開104入力・測定器を取得したもの。 [公開114本のP比較](https://github.com/wakairo/NewLang_Evidence/tree/355cca86e440122aa4dea1f3047a45cd7b66b2c9/cycle32/p/producer-exit) · [#2660公開対照](https://github.com/wakairo/NewLang_Evidence/tree/7516298c9e883deeb287e8e15325ff65e040f427/cycle32/p/canonical-terminal-selection) · [先行F公開原本](https://github.com/wakairo/NewLang_Evidence/tree/f27f58167eafe85805a4d685bd2348f88dbed885)
