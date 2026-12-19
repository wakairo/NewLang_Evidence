## 対応範囲

Pank Minus 0.7 §§7.1、25.2b、25.7–9 に沿って、具体的な固定 Copy Array の構築、whole Copy、値引数と戻り値、元の lexical loan を使う span 操作を C17 へ下げる。空配列と末尾の空 subspan、範囲を確認できる実添字の読み取り、単一の実要素に絞れる更新を含む。固定配置の要素数上限と、mode・scope・bounds・要素の同一性を CHECK で確認する。subspan の開始位置と長さには確定した範囲の証拠を要求する。

通常の直接呼出しと span 操作で実引数の一時値化を共有する。各実引数を記述順に一度評価し、subspan の実データ位置と長さ、`len`、`element` の位置計算にもその値を使う。空 span は C で `NULL + 0` を組み立てず、要素を持たない値として扱う。コンパイラ内の来歴検査と公開の適格性は従来の証拠に従う。

## 固定基点

- 保護 main と `spec-minus-0.7` の参照先は `06551992b3b22aa69e22d0e0a208da1550b597a3`。
- PR の base は比較 Draft #2341 の固定ブランチ `p2338-observed-integer-order` の `9d28e501bbbb1632b3ef1f5dccd3c02b69cb5e67`。この比較コミットを唯一の親とし、Array/span の43パスを今回の審査差分とする。
- HEAD `e7d7ff1969ca1a4abb3523a00bce1cf5d2557adf`、tree `80bae8d843d9aa63c2a3c1130131fa647066e249`。full-index diff 123,481 bytes、SHA-256 `dc169b365be23f4b72bdc0a022e51aac1a8e49fa09e645e28638bd4192b445f1`。

## 実測

- 停止候補では、後の引数が先の offset を書き換えた後に C がその変数を読み直した。元の CHECK と C17 は成功し、strict GCC／Clang の O0・O2 全4本で実行時 assert が失敗した。修復後は同じ原本で読取り値21、変更後 offset 1を確認し、通常／named C17 が一致。 [初回 STOP](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7860946313) · [修復の初回実測](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7861145992)
- 独自の読み取り対照では実値97、空範囲も含む作用3回、通常 call の先行値3と更新後4を確認。書き込み対照では旧値63、現在値45、隣接値12/108、Copy 元63を確認。後の作用で元変数が範囲内になっても、先に評価した範囲外の値は拒否する。
- Array/span 正例14・拒否10を普通の入口で検証。モードとスコープの拒否、範囲外と元の別要素に対する拒否、標準出力ゼロと名前付き出力保全を確認。旧 P541 の構築形は現行 CLI で strict native まで通る。凍結 opt-in 対照の拒否と rollback も検証する。
- 重点 CTest 99/99。ASan/LSan と UBSan はコンパイラと生成 C を計器化した各4/4。追加の書き込み対照で registration 350・CHECK 191 の OOM rollback、名前付き出力の fault 704箇所、保存と回復を確認。ローカルはこの重点範囲で、全件の Required は自然 PR CI で測る。

[P #2338](https://github.com/wakairo/NewLang_Compiler/issues/2338) · [修復 RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7861016353)
