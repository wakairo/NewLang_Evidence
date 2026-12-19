## 現在の修復 · `0add76f8070aed2d44b5dd305d933079d10027f1`

#2338 の C 指示に沿って、同じ Draft の固定 Array 値渡しと字句 write span を修復しました。基点は Pank Minus 0.7 の protected main `a1b7c55afcd6232f9d630ee051df6be8d72d2c08` です。[C 指示](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7863323911) · [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7863341078) · [編集前 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7863415898)

- 旧 HEAD `56d89e2699a485b4d5df25ca605cd8812b9dbfde` で、同じ複数要素 span の `len` と不変添字だけを比較する対照が、書込みのみでは helper 内、スキップを含む形では該当直接呼出しで CHECK/C17 の P7 に止まりました。連続呼出しの固定原本は 1,715 B・SHA-256 `02d1e8172835db352e9a6a270ebe754b24ec61e81a92302ddd41223d9482fd3f` です。
- 到達する書込みは実添字から得られる単一の子と既存の Change 証拠で扱います。定義時と保持する非到達腕では、同じ字句 loan の実 span の `len` が区切る各候補の配置・mode・依存を確認します。C17 は保持腕のスキップを再検証し、生成 C は元の guard の内側で実値による一回の書込みを行います。確定したスキップの正常結果からは変更のない Array を利用できます。
- 対象は同じ固定 Copy Array を返す通常関数の範囲です。到達する書込み先が実際に曖昧な対照は P7、`<=` と別由来の範囲外添字は bounds 拒否です。既存の mode／scope、別 span の固定長を使う正例と複数参照先の拒否を回帰で確認しました。
- 書く→飛ばす→書く対照は `(31,72,89)` → `(31,72,89)` → `(31,72,97)`。元値は `(31,54,89)`。先頭で飛ばす配置、Copy した添字・長さ・span・要素 ref、loan 後の値の算術利用も確認しました。
- Copy extent の照会で、割当失敗が CHECK の OOM と C17 の資源エラーまで伝わるようにしました。固定 608 B 原本で登録／actual CHECK rollback 678／297 点、名前付き出力保全 1,091 点を検査し、後段の range workspace OOM 4 件を確認しました。旧 P7 と C17 未対応への誤分類は編集前 FIRST に記録しました。
- 最終 tree の p2338 12/12、関連回帰 18/18、ASan/LSan と UBSan は各 5/5。固定対照の正例 6 件は GCC/Clang strict C17 O0/O2 の 24 native 実行で通過。負例は stdout 0 B、既存の名前付き出力の bytes・inode・mtime と未作成出力を保全しました。Required 全件は自然 CI に委ねます。

- 公開前の案Aで別の P サブエージェントが固定候補を読み、公開を止める所見はありませんでした。追加の `store` 対照でも GCC/Clang O0/O2 の実値を確認しました。

tree `68a05006454273bf50c250327ffba2010dd2e00e`、唯一の親 `56d89e2699a485b4d5df25ca605cd8812b9dbfde`。main→HEAD の full-index 差分は 66 paths・235,098 B・SHA-256 `4530595b3356d2b2ae4c4e8785cc782bde9c520a35988e370a7955f58d6ff5e9`。今回の親→HEAD の差分は 10 paths・50,464 B・SHA-256 `1b4e6ee7388902f9ffba1d1a6d614e1e46ae3ccf8eda3fb157d9312267b934d6`。

---

ここからは旧公開 HEAD の記録です。

## 現在の修復 · `56d89e2699a485b4d5df25ca605cd8812b9dbfde`

[#2338 の C 修復指示](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7862765928)と[到達辺の補足](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7862801456)に対応する、既存 Draft #2342 の通常 fast-forward 更新です。旧公開 HEAD `f034eaf762ee56c250a5e8f5418f52d9e2e75c4c`、初回 RED と原ログは保持しました。独立 R の私有原本・oracle は参照していません。

### 固定 identity

- 公開 HEAD `56d89e2699a485b4d5df25ca605cd8812b9dbfde`、tree `4dc6bb108d21538c057304d8a61d29462935453c`、唯一の親 `f034eaf762ee56c250a5e8f5418f52d9e2e75c4c`。実 base は protected main `a1b7c55afcd6232f9d630ee051df6be8d72d2c08`。
- main→HEAD は 62 paths、full-index 202,049 B、SHA-256 `8bb232b7790070f4306778e9dfe9fce107dc4a2a1104019de1ddb9f66056b27e`。今回の親→HEAD は 7 paths、19,440 B、SHA-256 `6fba04b9e23840101b1d830bb7a31cd051beac9ded8fb6c76bc3ca368153e4fc`。

### 初回結果と修復の範囲

- P が固定した 1,509 B の正例 `array-other-length-skipped.nl`（SHA-256 `52facc3edf1377f4d0d7836182e27da0906c852e05fce3ebd05ea79f7fee4ed1`）は、同じ by-value Array helper を「書く→飛ばす→書く」と呼ぶと、旧 HEAD の 2 回目の直接呼出しで CHECK／C17 `P7-SINGULAR-REF-PRECISION`、stdout 0 B でした。最初の呼出しのみの対照は通過。別の曖昧な添字では P7 拒否を維持します。
- 固定 Array 内の別 span の長さを数値境界に使うとき、実 Copy を辿って同じ字句 loan・scope・place・incarnation・mode と元配列の配置を確認し、その span 自身の checked producer による固定 extent だけを採用します。実際に `element`／`replace` へ進む辺の添字と対象 span の証明は別に必要です。書込みを飛ばす正常辺では、元値・結果・world の整合を保ちます。
- 正例の実値は元 `57`、初回更新 `71`、飛ばした後 `71`、次の更新 `97`、兄弟 `29`／`83`。別長さだけの guard、Copy した長さ、直接 subspan、比較順の変形を確認。書込み先が二つに残る対照、`<=` だけの対照、既存の mode／scope／bounds／複数更新先の拒否は維持します。

### 同一修復版の局所検証

- 通常 `p2338_*` 8/8、影響を絞った既存回帰 10/10（P634 履歴 hash、P605、Array、nominal、pointer、sum を含む）。正例は CHECK→C17→strict GCC/Clang O0/O2→native 実値まで。負例は CHECK/C17 の同じ診断、stdout 0 B と名前付き出力の inode／mtime／bytes 保全。
- 対象 ASan/LSan 3/3、UBSan 3/3。短い独立 fault 原本で登録 OOM rollback 631 点、actual CHECK OOM rollback 276 点、名前付き出力 fault 1,015 点の保全・cleanup を確認。長い初回 ASan fault 試行は中断ログを残し、同じ初回 P7 を再現する短い原本で再実行しました。
- Required 全件と全 shard はローカルでは未実行です。自然 PR CI の実 run と結果は #2338 の handoff で区別します。

---

以下は旧公開 HEAD ごとの歴史的記録です。現行の対応範囲と検証結果は上記を参照してください。

## 現在の修復 · `f034eaf762ee56c250a5e8f5418f52d9e2e75c4c`

[C 指示](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7862366101)の分岐と配置の修復。tree `434483ec2323becd04676c378f4d137473e01964`、唯一の親は旧公開 `ab2859313b8470542c846916397e36d431818674`、実 base は protected main `a1b7c55afcd6232f9d630ee051df6be8d72d2c08`。58パスの full-index 差分は 188,453 B、SHA-256 `fc4fea0f0cfc831ffb5cdcf08fcf1f25ab4cde4c9ce79153ecfb75aad2e1c217`。

- **根拠。** 書込み腕の条件と実呼出し値が矛盾したら、その特化値を要素位置に残さず、同じ字句 loan・span と条件から位置を再証明できる場合だけ CHECK と C17 の共通経路へ渡す。再照会が空、範囲外、矛盾または不成立なら `SPAN-ELEMENT-BOUNDS` で出力前に拒否。実 `mode/scope/bounds` と一意の child の検査を保持。
- **固定対照。** P 独自の `Array<usize,3>` 値 parameter/result と write span。最初の呼出しは位置1を57→71、次はガードで書込みゼロ、次は71→97。元値・更新値・保持値と兄弟29/83を後続の普通の呼出しで確認。同じ span のガード、Copy、添字導出、条件順は通る。別の部分 span の長さだけで位置を証明する3形は CHECK／C17 とも出力前に拒否し、既存・未作成の名前付き C を保全。別 span と組み合わせても独立の literal bound が位置を証明する形は通る。
- **局所検証。** 通常 GCC の影響 CTest 167/167、ASan/LSan・UBSan 各 p2338 6/6、全6正対照の GCC/Clang strict C17 O0/O2/native 24実行、凍結 P534/P541 24旧新一致。新対照の登録 OOM 2,891、CHECK OOM 2,258 と名前付き出力 fault 5,387 箇所で rollback・回復を確認。元の実引数順対照の C バイトも前版と一致。全件は自然 Required CI に委ねる。
- **独立性と境界。** 旧 HEAD で独立 R `x9d` は後続直接呼出しの CHECK `P7-SINGULAR-REF-PRECISION`。この修復 HEAD での R 原本は P 未実測で、独立再測定を待つ。私有 R 原本には触れていない。Option payload を IF の後で whole join する追加試行は旧新とも `P6-JOIN-PRECISION` で止まるため、この修復の合格とは数えない。

自然 PR CI は run `50456504814`（Required validation）、`50456504811`（reference）、`50456504880`（Early）で起動し、公開時点は進行中。Ready と merge は C が判断する。

---

## 旧 HEAD ab285931 の記録（履歴）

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

