# Track F #2467 の固定候補レビュー

第7回の通常関数境界の独立レビューで得た資料です。`NewLang_Compiler` の基線は `103c058dc362e74732f79d1f86017387973bcdb5`（tree `ba8479b00b1562846237d128d4e9b151e5e83b9c`）、固定候補は `5377f2cf6e3c21eb0f9ee04bd9470cf09aa9f762`（tree `b21ba9d1eba4f7f56687e1dd6c61b82d3ae7a4a4`）です。[C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8011763804) · [候補 PR #2470](https://github.com/wakairo/NewLang_Compiler/pull/2470) · [Track F の報告](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8012322998)

公開の直接呼出しと中間関数を挟む形では、実値と元の解放順を確認しました。GCC 14.2 の frontend-only Debug ビルドで、選択した CTest 26件が通過しました。等価な明示 `return` を使った形では CHECK が exit 0、通常 C17 生成が `V1-BACKEND-UNSUPPORTED` で exit 4 でした。失敗例は C17 出力前に停止しました。

| パス | 収録内容 |
| --- | --- |
| `inputs/` | 候補の公開 `transfer.nl` を基に F が作った再現入力と対照。各 `.nl` は測定に使ったファイルの元のバイトです。 |
| `observer/inspect-unit-results.c` | CHECK 済みの allocation MATCH を読み、結果個数がゼロの腕とそのブロックの結果欄を表示した観測コード。 |
| `logs/ctest/`、`logs/build/` | 候補の選択 CTest と基線・候補・カバレッジ構成のビルドの元ログ。 |
| `logs/gcov/` | 固定候補の通常末尾、明示 Return 二形、呼出し元の失敗腕の明示 Return を計測した gcov の元テキスト。 |
| `logs/console.json` | レビュー時のツール出力と終了コードの転記。試行の全体終了コードと、本文に記録した個々の CLI や native の終了コードは観測単位が異なります。 |
| `generated/` | レビュー時の生成 C。専用 LiveTail 三例の基線側と候補側のバイト比較、および公開原形・対照の生成結果です。 |
| `provenance/` | 元コミット、観測条件、公開原本の識別子、独立取得の確認記録。 |

公開の `t2_fn.nl` は NewLang_Evidence の `288391f281fcb652e9f3cf9bbb40ad6b6624cb73` にある `v2417/pank/t2_fn.nl` と同じ Git blob `a6327f2ff9049813c531e34f89828d7de105ef7a` です。`transfer.nl` と登録テストの原本は固定候補の `tests/p2463/` から取得できます。収録した入力は公開例からの F の対照です。[公開の原形](https://github.com/wakairo/NewLang_Evidence/blob/288391f281fcb652e9f3cf9bbb40ad6b6624cb73/v2417/pank/t2_fn.nl) · [固定候補の公開テスト](https://github.com/wakairo/NewLang_Compiler/tree/5377f2cf6e3c21eb0f9ee04bd9470cf09aa9f762/tests/p2463)

候補を `5377f2cf6e3c21eb0f9ee04bd9470cf09aa9f762` に固定し、GCC 14.2、CMake 3.31.10、Python 3.12.14 で測定しました。使用した構成とコマンドです。

```sh
cmake -S . -B build-f2467 -DCMAKE_C_COMPILER=/usr/bin/gcc-14 -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_BUILD_TYPE=Debug
cmake --build build-f2467 --parallel 4
ctest --test-dir build-f2467 --output-on-failure -j 4 -R '^(p2463_|live_tail_handoff_|live_tail_return_|typed_owner_|custody_(source|native|definition)|p2412_)'
```

直接形と中間形の最小の明示 Return 対照には、それぞれ `inputs/direct-owner-explicit-return.nl` と `inputs/relay-return-call.nl` を使いました。固定候補の `newlangc` で `--check` と通常の C17 生成を実行すると、上記の終了コードを照合できます。`inputs/relay-return-both-unit-tails.nl` は同じ中間関数の明示 Return を通しながら、呼出し元の二つの allocation MATCH 腕の末尾を `unit` にそろえた対照です。

`MANIFEST.json` は資料ごとの相対パス・バイト数・SHA-256・Git ファイルモードを記録しています。検証時の GitHub の固定コミットと別の checkout からの復元結果は `provenance/` に保存します。
