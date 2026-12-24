# Track F · #2467 の統合候補

- [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8013626916)
- [固定候補 `9a483d431f39f4a5675724f19b1f47f875be832e`](https://github.com/wakairo/NewLang_Compiler/commit/9a483d431f39f4a5675724f19b1f47f875be832e) の tree は `00b323a063e6bbb7e70a0659cbdf1a2ed89ff0a3`。
- [規範 Pank Minus 0.7 の固定版](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/docs/reference/NewLang_v0_spec.md)
- 前回の入力は [`c77270d08d80926798586d751f2ed26d1531a5b2` の証跡](https://github.com/wakairo/NewLang_Evidence/tree/c77270d08d80926798586d751f2ed26d1531a5b2/f2467) から復元し、再使用したファイルを旧 manifest と照合した。

## 観測

独立入力27件のうち、21件で CHECK と標準出力・名前付き C17 の双方が成功した。GCC 14.2.0 の厳格な C17 を `-O0` と `-O2` で使い、観測器で合計158実行を確認した。対照3件と範囲外を確認した3件では CHECK が診断し、既存の名前付き出力と未作成状態が保たれた。観測器の `A`、`N`、`F` は、確保成功、失敗、解放を表し、番号は実際の確保試行順を表す。元の観測器は固定候補の [tests/p2429/trace.c](https://github.com/wakairo/NewLang_Compiler/blob/9a483d431f39f4a5675724f19b1f47f875be832e/tests/p2429/trace.c) にある。

- 直接・中間関数経由の末尾式、`return call(...);`、呼出し文と `return unit;` は、正常 `A1 A2 F1 F2`、初回失敗 `N1`、2回目失敗 `A1 N2 F1` で一致した。本体の終端や呼出し元の失敗 arm に Return を置く対照と、非 unit の退出値と通常値を持つ対照も通過した。
- IF、値 MATCH、固定フィールドのリンク、Some/None、読取りを関数に渡す対照で実行時の値を確認した。検査済みグラフで両候補の place、incarnation、backing が保持され、貸出の scope が同じ実 Domain の source loan と一致した。
- 確保結果を束縛してから別の確保を行う例は C17 の束縛位置で最初の試行を発行し、消費 MATCH では同じ carrier を使った。元の Allocation/Storage は Some に現れ、None では発行されない。
- Domain sum の単純な値移転では、live root を保持したまま、元の Domain を一関数への引数と戻り値、読み取り loan 内のタグ観察、消費 MATCH、破棄と最終化まで追えた。名前付き借用 payload、同型 sum の関数を介した再転送、同時に二つの未消費確保結果は CHECK で停止した。

関連 CTest 45件はすべて通過した。初回は `p2397_if_field_replay_owned.unit` の実行ファイルが未ビルドだったため、その実行ファイルをビルドし、当該1件を再実行した。初回と再実行のログを保存した。frontend-only の Debug ビルドを使用した。

## 証跡と再現

- [独立観測の各終了値とトレース](observations/independent-matrix.json)、[検査済みグラフの観測](observations/inspected-checked.log)、[CTest 一覧](observations/ctest-regression.log)、[未実行分の再実行](observations/ctest-regression-rerun.log)。
- `observations/inputs` に当該実行のソースを、`observations/generated` に受理された入力の C17 を置いた。検査済みグラフの出力には同じソース操作の履歴断片が含まれ、ネイティブの回数は確保・解放トレースで照合した。
- 新規の一時作業場所に、固定 SHA の Compiler を `candidate`、先行証跡を `prior-evidence` として配置する。CMake 3.31.10 と GCC 14.2.0 で `cmake -S candidate -B build -DCMAKE_C_COMPILER=/usr/bin/gcc-14 -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_BUILD_TYPE=Debug` と `cmake --build build --target newlangc` を実行する。コピーした `observations/verify.py` を Python 3.12 で実行すると独立観測を再実行できる。
- `inspect-checked.c` は固定候補の `include` と `tests/support` を参照し、ビルド済み静的ライブラリ `newlang_semantic`、`newlang_parser`、`newlang_lexer`、`newlang_checked`、`newlang_syntax`、`newlang_source`、`newlang_diagnostic` にリンクする。入力を一つ渡し、既存の検査済みグラフを読み取る。
