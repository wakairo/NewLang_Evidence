# 第24回統合差分の独立審査 · Track F

**採用可。** 単一の通常ループで実ownerを運び、別領域のHeapArrayを所有者入り直和として受け取る既存の選択範囲。 [統合RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8183239079)

| 対象 | commit | tree |
|---|---|---|
| RELEASEの先行main | `50a98a8584d2387f5ae328a54aac56e911d141cd` | `033c0c30d60080b50f009dcec0c4e5c2cfafc237` |
| 固定統合審査版 | `5e6eeef34fbda28040c9571351236a1aaef9808e` | `fe24e89fbd7030855be7ef0b4b2413e9d7ae24b4` |
| Clang整形後の現行HEAD | `f2fbf9357c870b834f604be21ddc078904ec372f` | `06763bf870d26ea61ea467350f5efe72c8d324f2` |

統合審査版は取り込み側の親 `89133163b1dbdf71f28a0c9fb857b478bf2c54f7` と同一tree。Cが原本を測った台帳追記前の合成 `410d2b3671c1c590486b6594202247f9636035c5` からの差は `ci/minimum/corpus.tsv` の6行のみ。整形後HEADは固定版の直接の子で、変更は `src/control.c`、`src/copy_body_internal.h`、`src/semantic_check.c` の改行・字下げ。 GCC前処理済みトークンは、変更ヘッダを含む `src/control.c` と `src/semantic_check.c` の両翻訳単位で一致した。現行HEADを別ビルドし、C原本の生成Cと20実行、および独立7本の通常CHECK／C17／監査・先頭診断、二つの正例の生成Cと52実行が固定審査版に一致した。 [Cの整形追記](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8183354941)

## 合成で成立した保証

[Pank Minus 0.7とerrata](https://github.com/wakairo/NewLang_Compiler/tree/5e6eeef34fbda28040c9571351236a1aaef9808e/docs/reference) の §§13.5c、16.3.7、18.1a、24.1b、26.26a、27.3、27.5–9、28.9、34.9。Development Process §4.2 と DI-040／049／058／059 では、実領域と退出責務、普通のスコープ、所有者を運ぶ直和をKEEP。公開成果物だけによる一般の証明やHeapArrayをownerループ引数にする形の取扱いはDeferredのまま。

- [要約側](https://github.com/wakairo/NewLang_Compiler/blob/5e6eeef34fbda28040c9571351236a1aaef9808e/src/told_call_internal.h#L173) は呼出しの実引数へ前提・効果を当て、直和payloadへの数値範囲の適用を避ける。消費MATCHで選んだ実payloadを受け持ち、旧領域の長さを新領域の証明に使うには別の根拠が必要。C原本の中継定義 `forwarded` は本体遮断の定義試行を通り、旧領域の長さで添字を検査する呼出し側 `check` は `SPAN-ELEMENT-BOUNDS` で本体を要求した。通常CHECKとC17は、実本体と同じ領域に戻る経路を確認して受理した。
- [ループ側](https://github.com/wakairo/NewLang_Compiler/blob/5e6eeef34fbda28040c9571351236a1aaef9808e/src/control.c#L1425) は各Continueに同じ実ptr・Allocation・LifetimeDomain、Copy引数、外側frameとrawの包含を要求する。[Breakの共通合流](https://github.com/wakairo/NewLang_Compiler/blob/5e6eeef34fbda28040c9571351236a1aaef9808e/src/semantic_check.c#L16986) は各normal Breakのrawを結果ownerの移転前に合流する。Returnは関数退出側で実責務を検査する。
- 独立正例では各反復から `look → relay → choose` を実行し、長さ7の旧HeapArray（値83）または長さ2の新HeapArray（代替値59）をMATCHで受け、現在長で添字を守ってその周に解放した。これとは別の実rootとCopy欄を次周へ運び、実rootの値61と外側rawの31／91・107を確認。成功時は各二周、確保失敗時はReturnからrootと外側rawを清算した。C原本の4箇所と、独立正例各12箇所すべての確保失敗を注入した。
- 効果を持つ独立正例では `choose` と `relay` が実 `counter.n` の `Change` を記録し、`counter` の書込み貸出しを前提とした。Copy欄を書き換える正例と新旧HeapArrayの正例は、本体を遮断した定義試行でも `relay`、`look`、`combined` が `told`。書込み後に旧値7を根拠に1を足す対照は、定義試行で `USIZE-ADDITION-PRECISION`、通常の本体再検査で実際の `USIZE-ADDITION-OVERFLOW`。合法な返却を使っても、別Domainの次周への移転は `P14-LOOP-CARRY`、normal Break片側のみのraw未初期化は `P4-UNSPECIFIED-READ`、短い新HeapArrayへの旧長さ使用は `SPAN-ELEMENT-BOUNDS`、返却payloadの責務放置は `P5-SCOPE-OBLIGATION`。通常CHECK・C17で各5負例の先頭診断が一致し、既存出力・未作成出力も保全した。

## 実測方法と範囲

Debian 13 x86-64、GCC 14.2.0、CMake 3.31.10、Release frontend-only。C公開原本 `owners.pank` は改変せず、SHA-256 `f2c5ac27d63cdd57aa340ad38494d6bc118fd1e35281db763e327d303c50359c`。厳格C17・GCC O0/O2、通常とASan＋UBSanでC原本は20/20。独立正例2本は通常52/52、ASan＋UBSan 52/52、返却領域の選択ごとの値と実確保・解放順が期待に一致。通常監査の比較は原本13件、独立正例各38件で `wrong` と `open` は0。独立正例の通常監査の `answered` は0。別オブジェクトだけに公開observerを適用して定義試行の `told`／`needs-body` を記録した。

本体遮断は定義ごとの試行で、後続の通常判定も実行する計測器を使用した。定義試行の完結性は分割コンパイルの公開契約を意味しない。両機能の個別審査、全CTest、実main Full、Clangは再試験していない。単一の実ownerを運ぶ範囲を越える形、別ownerの循環、HeapArrayループ引数、Breakなし境界、§18.1cのHoldingは今回の合成判定の対象外。 [#2632のF報告](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8182889508) · [#2634のF報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8183188073)

初回固定 `971ae8b359a13400a9607d6466d4b8e77b851388`、別Domain対照 `c89220a7be250d900087f938ad1bec2496ab2618`、非空のChange対照 `035568e7fa4da368c6bad53d3e32540d14cd2696`。各対照はその初回実行前に入力とオラクルを固定した。
