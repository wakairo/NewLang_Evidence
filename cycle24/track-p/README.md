# 第24回 Track P 所有者を返す直和の関数要約

公開基点は `a7d6f11abb83f458a0806242932b3217d4a47478`、tree `a8bbd7effde4d5082b8dd3b602319426a3ecf2b0`。回帰を含む固定候補は `c8dc410675ef0ccb3271354aa69a1318f3dde0fb`、tree `46b7fa25b8ef497629eaa824f378740807d9f43e`。生産差分は `85d3a07ed1b72ca11b9700001b1304a83a9fa6f9`。通常のGCC 14.2 Release frontendのSHA-256は `e052e720a2f7dfb58ed74e72872666ed47aaff4b4bbacb9a6f441f321c9514ae`。 [公開候補](https://github.com/wakairo/NewLang_Compiler/tree/c8dc410675ef0ccb3271354aa69a1318f3dde0fb) · [第24回方針](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8181663175)

返り値が普通の所有者入り直和で、各payloadが従来の要約で扱えるデータ、`HeapArray`、またはその積に収まる場合を対象にした。実体の返却・解放を既存の検査で確かめた後、呼ぶ側では返り値全体を移す。配列欄の `Exchange` とspan要素への `Change` は既存の実引数・貸出しの検査を経て適用する。 [§13.5c、§26.26aの正本](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/docs/reference/NewLang_v0_spec.md)

| 観測した条件 | その条件で使えた事実 | 追加確認が要る境界 |
| --- | --- | --- |
| 直和を値で受け、実variantを消費MATCHで選ぶ | 選んだpayloadの所有者を一度解放できる。空のvariantとCopy payloadのvariantは配列の責務を持たない | 結果全体を捨てる形、所有payloadを残す片腕は従来の所有者検査が拒否する |
| 同じ型を返す2種類の実装 | 旧領域を返す版と短い新領域を返す版の両方で、解放だけの呼出しと現在長で守る呼出しは要約だけで通る | 旧長さへの依存は領域同一性と途中の変更を確かめる。元を返す正例は本体検査で通り、新しい方は `SPAN-ELEMENT-BOUNDS` |
| 固定配列欄への交換と転送 | write貸出しと実引数を照合して `Exchange(p.data)` を伝え、現在長の取得から証明を組み直す | 同じ実refの二渡しはapart前提を満たさないため本体で確認する。旧貸出しと旧長さを使い続ける対照は拒否 |
| 引数なしのC関数を直接・中継経由で3回呼ぶ | 2回目の結果を捨てても3回実行し、どちらも開始から `C1 C2 C3`。返した配列は3要素か、確保失敗時の空variant | 呼出し順と実行回数は、値の関係やcaller placeへの効果とは別に維持する |
| Cの `span<write,u8>` と所有者入り結果 | 呼出しと中継の両要約に `Change(buf[])` が残る。返却用の確保に失敗しても実際のC書込み値7と元配列の解放が残る | 書込み後の要素の値は新たに確かめる。以前の値に頼る加算は `INTEGER-ARITHMETIC-PRECISION` |

## 本体なしの測定

[固定助言試作](https://github.com/wakairo/NewLang_Evidence/tree/b0829ed92d057be86f8b97fb1a6b39606ec06e99/advisor-probes/compiler-a7d6f11a)と同じ七公開履歴の550入力を、パス・Git blob・SHA-256で固定した。通常の両版で421受理、129拒否。先頭診断を含む差は0。本体なしの試行は定義を単位とし、既存の署名と収集済み要約で呼出しを検査できた数を記録する。

| 区分 | 基点 | 固定候補 |
| --- | ---: | ---: |
| 全定義が本体なしで通過 | 331 / 421 | 398 / 421 |
| 第21回の公開20原本 | 0 / 20 | 15 / 20 |
| 呼出しのある定義で本体が必要 | 161 / 1,649 | 46 / 1,649 |
| 対象外のプログラム | 0 | 0 |

残る46定義の最初の理由は、要約が無い22、要約の前提14、`usize` 加算6、その他の整数演算4。測定器を入れた対実行の合計wallは26.323秒と26.326秒、最大RSSは78,052 KiBと79,804 KiB。通常CLIと強制の本体検査は別の行で記録する。時間は同じホストで入力ごとに先行するバイナリを交代させ、RSSは各processから採取した。

強制本体検査の別比較は同じ550入力で419受理、131拒否。通常で通るS30とV07がそれぞれ `USIZE-ADDITION-PRECISION`、`P3-RESOURCE-LIMIT` で止まった。その対実行では通常と強制本体で合計wall 30.970／387.321秒、ユーザーCPU 17.208／310.269秒、最大RSS 78,812／1,441,188 KiB。G07はどちらも受理され、ユーザーCPU 0.311／10.034秒、最大RSS 57,768／1,322,548 KiB。S30の通常CHECK・C17・nativeは通過し、要約監査では `USIZE-ADDITION-PRECISION` が残った。

## 固定候補の対照

追跡CLIは3,021入力が通過。従来3,017行と新規4行を照合した。通常・本体先・要約先の新規登録で、所有者の取得と解放、空およびCopy variant、古い長さ、別名、確保失敗、C連携を確認した。GCC通常の168と、Clang通常、GCC・ClangのASan+UBSanの168を合わせて336 native。Clang 23.1.3 Debug ASan frontendの焦点4登録も通過した。関連Release 17登録も通過し、`p2596_ways` は45.75秒。

未変更の G07・V07・S30 は通常CHECKと記名C17、GCC 14.2・Clang 23.1.3のO0/O2と両サニタイザの24 nativeを通過。解放順は各構成で一致し、確保・解放はそれぞれ14・18・3。B19は従来の `FIELD-STALE-BASE` で拒否。小型の `Option<HeapArray<u8>>` 返却で、compiler側の875箇所の確保失敗と記名出力の3故障を注入し、元ファイルの保持・一時出力の除去・復帰を観測した。

資料の対象はこの固定候補の手元観測。LLVM構成の全件と統合判断はCが自然CIで確認する。 [Draft PR #2632](https://github.com/wakairo/NewLang_Compiler/pull/2632)
