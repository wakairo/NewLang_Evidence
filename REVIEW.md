# 第24回 Track F 独立審査

**判定は採用可。** [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8182234120) で指定された [PR #2632](https://github.com/wakairo/NewLang_Compiler/pull/2632) の実装範囲に適用する。

| 固定物 | Git ID |
|---|---|
| 基線 | `a7d6f11abb83f458a0806242932b3217d4a47478` |
| 審査候補 | `c8dc410675ef0ccb3271354aa69a1318f3dde0fb` |
| 候補tree | `46b7fa25b8ef497629eaa824f378740807d9f43e` |
| 初回対照と期待 | `1948e674e82d7d2302f25636349d1cae01bfc04c` |
| 確保を交換の外に置いた対照 | `8e0ad1939b9e3b8e706d3fdc173d5439a3f88c3d` |
| 貸出しの追加対照 | `7d031aef26f23c7ed6169453441de69fd15abfd9` |

## 規範・実装の照合

- [Pank Minus 0.7](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/docs/reference/NewLang_v0_spec.md) と [errata](https://github.com/wakairo/NewLang_Compiler/blob/a7d6f11abb83f458a0806242932b3217d4a47478/docs/reference/NewLang_Minus_0_7_Errata.md) の §3.2c、§§13.5a–c、17.4、26.26a、27.3–4、28.7–9、31.2 を照合した。実variantで移る所有者の終了責務は受け側の消費MATCHに残る。所有者なしのvariantが既知でも、この型の捨て可否は静的に判定する。同じ領域の長さを再利用できるかは実値と到達経路に依存する。対象規範のファイル差分はゼロ。
- [候補の要約適格性](https://github.com/wakairo/NewLang_Compiler/blob/c8dc410675ef0ccb3271354aa69a1318f3dde0fb/src/function_summary_internal.h#L404) は従来の `lent_data` に、各非空payloadが同じ条件を満たす普通のowner入り直和を加える。答えを実領域へ結びつける処理は既存のまま。[`told_ranges`](https://github.com/wakairo/NewLang_Compiler/blob/c8dc410675ef0ccb3271354aa69a1318f3dde0fb/src/told_call_internal.h#L198) は直和へ降りない。候補の同一owner例では中継定義が要約で進み、添字証明を行う呼出し側定義は `SPAN-ELEMENT-BOUNDS` を理由に本体を要求した。通常CHECKでは実本体が同一性を証明し受理する。新しい短い領域を返す対照の旧長さによる添字は通常の両入口で拒否された。
- [Exchange適用](https://github.com/wakairo/NewLang_Compiler/blob/c8dc410675ef0ccb3271354aa69a1318f3dde0fb/src/told_call_internal.h#L146) は実placeの書込・貸出条件を照合して旧要素と長さの事実を落とし、固定fieldの効果を外側の呼出しに記録する。[`summary_refuses`](https://github.com/wakairo/NewLang_Compiler/blob/c8dc410675ef0ccb3271354aa69a1318f3dde0fb/src/function_summary_internal.h#L1090) は実引数のapartも照合する。追加した分離例で別fieldへのChangeとExchangeが中継され、別領域のspanは有効だった。同一実引数の正例では監査がapart不成立を記録し、通常の本体再検査で受理した。渡した旧要素を交換後も使う対照は `HEAP-ARRAY-IN-USE`、短い新fieldを旧長で読む対照は `SPAN-ELEMENT-BOUNDS`。C17拒否時は既存ファイルの内容・inode・時刻と未作成の状態を保った。
- §31.2 の外部C呼出しについて、Cライブラリの実行で、捨てたscalar結果を含む三回の呼出しと後続の `mark` を `S7 S14 S21 M21` の順で確認。確保成功は `V5` と `A1 F1`、失敗は `V0` と `N1`。両固定版のGCC O0/O2で一致した。公開write対照の書込は両版で `V7`。書込前の値を前提にした加算は両入口で `INTEGER-ARITHMETIC-PRECISION`。

## 実測

旧領域・新領域・ownerのないvariant・割付失敗を組み合わせた独立例、同一ownerを返す例、現在長を使う例のnativeは、GCC厳格C17 O0/O2で各版24/24。静的な破棄は `P5-SCOPE-OBLIGATION`、payloadのwildcardは `P6-PAYLOAD-DISCARD`。交換の追加正例は各版14/14、貸出し保護の追加負例は両入口で拒否。最初の交換対照4本は両版で `RESULT-MATCH-CONTINUATION` に先に達した。確保を呼出し側に分けた対照で目的のExchangeを測定した。途中で組込み名 `take` に衝突した入力と、先に要素添字診断へ達した入力も履歴に残してある。

[#2628の固定20本](https://github.com/wakairo/NewLang_Evidence/tree/3973fef0d8d95a5e259cd9a2f4b83037f10d9237/cycle23-f) は両版・両入口で11受理／9拒否、先頭診断一致、正例native各版40/40、拒否時の出力保全9/9。特殊loopを含む判定の実装ファイルは基線と同一。候補で過去の別coverage計装は再走していない。

[S30原本](https://github.com/wakairo/NewLang_Evidence/blob/8465a196cd44264298e57418f4b9f7125ac7482b/good/S30.pank) は SHA-256 `b666ea30e871eb9e10e7ebf320f11eac6eb5981c5a38b04bdef8cbf11595498a`。両版の通常CHECK・C17・GCC O0/O2が通り、原本のassertと各実行の確保／解放3/3が一致した。監査入口は両版とも72行の `USIZE-ADDITION-PRECISION` で終了3、`wrong=0`、`open` は加算2・探索上限3。

| 入口 | 基線 | 候補 |
|---|---:|---:|
| 公開550本の通常CHECK（終了0/3） | 421/129 | 421/129 |
| 公開550本の通常C17（終了0/3/4） | 246/205/99 | 246/205/99 |
| 本体なしの定義試行で完結（通常受理421本中） | 331 | 398 |
| 本体を要した定義（呼出し付き1,649定義中） | 161 | 46 |
| 大きい公開20本の定義試行で完結 | 0 | 15 |

通常入口は基線・候補で終了コードと先頭診断が全件一致。通常C17拒否の既存出力保全は各版304/304。生成Cのハッシュが異なった28本は、両版ともGCC厳格C17 O0でコンパイル・実行が全件終了0、標準出力・標準エラーも一致。候補に登録された最小コーパスは3,021/3,021。公開コーパスの入力別wall秒、最大RSS（KiB）と集計を保存した。逐次一巡の最大RSSは通常CHECKで78,704→78,752、通常C17で116,860→116,932。環境差や一般の性能差の推定には使わない。

## 確認範囲

本体なしの数値は、公表済み計測器で定義ごとの試行だけ本体を意図的に使えないようにした結果。試行の後に行う通常CHECKの最終可否と先頭診断は、計測器なしと全550本で一致した。実領域の同一性、呼出しごとの長さや戻りvariantを必要とする経路には、通常の本体確認が残る。分割コンパイルの成果物形式・一般保証、Deferred の位置や型、別FFI ABI、異なるtarget、全公開正例の全入力に対する実行同値はこの審査の対象外。
