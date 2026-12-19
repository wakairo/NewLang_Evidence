## 最新の審査対象 · 固定 Copy Array の値境界

- 保護 main と PR base は `a1b7c55afcd6232f9d630ee051df6be8d72d2c08`。HEAD `ab2859313b8470542c846916397e36d431818674`、tree `d39a3d744ea6bc41b2b29d73039c07b53da75b92`、唯一の親 `ce890d91d3760910af80397be094c5d74dbc82cf`。PR 全体 55 パスの full-index 差分は 180,876 B、SHA-256 `0de1022846bdce1874885703d18e9851578274b735be04b34f2193f014e84fd9`。今回の追加は7パス、33,765 B、SHA-256 `b52a04116aa2eb0d0367b1427ec48072cc7a07dd9a00dbacf0b23fe3c6631112`。
- 値で受け取った固定 Copy Array の字句 write loan で、ある呼出しの値だけでは書込み腕の添字区間が矛盾する場合、その腕を既に支配する source の条件と同じ貸出から発行した span の長さで再検査します。CHECK と C17 は同じ範囲照会を使用します。実際に到達する write の添字、元の配置、mode、scope と一意の更新先は引き続き検査します。複数の更新先しか証明できない形、範囲外、read-only と scope 逸脱は拒否します。
- P 独自初回では、固定 Copy Array を受け渡す2回目の呼出しで CHECK/C17 が `P7-SINGULAR-REF-PRECISION`。修復後は元値 0、書いた値 2、guard で書かずに保持した値 2、隣接値 29/83 を後続の通常呼出しで確認。1要素の部分 span の別対照は 57 → 71 → 71 → 97、隣接値 29/83。 [C 指示](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7861832373) · [P FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7862029503)
- 通常 CHECK、通常と名前付き C17、GCC/Clang strict O0/O2 と native、重点 CTest 167件、ASan/LSan と UBSan 各6件、追加2原本の OOM rollback と名前付き出力保全を確認。凍結 P534/P541 の24実測は旧版と同一で、元の実引数順対照は修復済み C を再現しました。全件は Draft の自然 Required CI で測定します。

<details>
<summary>前回修復の固定値と実測</summary>

## 修復版の審査対象

- 保護 main と PR base は `a1b7c55afcd6232f9d630ee051df6be8d72d2c08`。比較増分の採用済み tree は旧比較親と一致します。旧 HEAD から通常の早送りで更新しました。
- HEAD `ce890d91d3760910af80397be094c5d74dbc82cf`、tree `bedf4067a03a709a912031c2e4524dccab380785`、順序付き親は修復 `412f66908cdd432e19a6e89d050bc7c6b6c87d28` と上記 main。PR の51パスの full-index SHA-256 は `a6c1e79421c7b4b731d4c37edd3fe60c07923dca7ea781e0661baaab188daee0`。
- 普通の同名呼出しは字句解決で処理し、固定 Array の配置は unit と再解析した本体で揃えます。旧形式の認識は有限の歴史的な形に限ります。read loan 内で取り出した依存のない Copy sum の match は各正常腕の状態を検査します。Array の各要素が既存の Copy パッケージ検証を満たす場合は、正常 IF の書込み状態も既存の合流で処理します。
- Array/span の正例21・拒否17を通常 CHECK、標準／名前付き C17 と GCC・Clang strict O0/O2 で検証しました。重点 CTest 121件、ASan/LSan と UBSan 各4件。凍結 opt-in の標準出力・診断・終了コードは旧版と一致し、初回の実引数順対照も同じ C を生成して実行に通りました。追加4対照で OOM rollback と名前付き出力保全・回復を確認しました。 [C 指示](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7861272509) · [C 追記](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7861299584) · [比較増分の採用](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7861521298)

</details>

<details>
<summary>初回 Draft の固定値と実測</summary>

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

</details>
