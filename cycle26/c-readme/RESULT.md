# 第26回 READMEの手順確認

[#2641](https://github.com/wakairo/NewLang_Compiler/pull/2641) の `d44c723946d733950235b88b37ca120c0f669e7e` で、GCC 14.2.0/CMake 3.31.10、新規 `build-frontend` で README の通りにconfigure/build、例のCHECK、名前付きC17生成、厳格C17コンパイル、native exit 0、READMEと移設先のローカル参照を確認した。生成 `settings.c` を現物保存した。CMakeのツール経路はCloudに既存の `.venv` を利用した。

採用された実main `d6cb9442ea4539baaeb803d6ced3c84cc545a6bd` のtree `a42250ab673f988b7987e0cd8bfa0fdf0100de6d` は候補と同一。そのGitHub HTTPS tarを新規取得した。9,316メンバー計240,594,612 bytesを読み、候補の全てのパス・Git blob・モードと一致を確認した。
