# 第27回 Track M の裁定と通常入口

基線 Compiler `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`、tree `02e6e31ea512f666b2e17df03bad03e519205e39`、正本 blob `272bd6917caa484ad6313731e410f0375fecb49f`。固定GCC 14.2 frontend の `newlangc` SHA-256 は `ab32d594624df938718b47aa0c70e0b37a13c70dbfb52cb3ecaad369a725879e`。固定助言の両方の本文と診断に、現行の型、貸出し、移転、実元、各退出の規則を照合した。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8209664190) · [助言側の固定入力](https://github.com/wakairo/NewLang_Evidence/tree/608e9dc2d49c54ebcb0364cfce885d2bd3e151ad/advisor-probes/compiler-c7881021) · [固定規範](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md)

## 18組の適用範囲

ptr／Allocation／LifetimeDomain 側は **18本すべて版内**。HeapArray 側は17本が版内で、**15番の whole loan／replace だけ明示 Deferred**。同じ規則で比較できる17組では ptr 側6/17、heap側17/17。元の観測6/18、17/18も保持する。ptr側の15番を外す根拠は無いので、ptr側の実装修復の分母は18のまま。HeapArray側15番は選択済みの範囲を書き換えずに分けられる。分母を狭める errata は不要。42本を固定基点で通常CHECKし、公開された終了値と一致した。 [組ごとの条文](pair-scope.tsv) · [組ごとの判定](observations/c788-pairs.tsv) · [§3.2c](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L383-L439) · [§26.26a](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L7244-L7274)

| 組 | 確認した位置 | 固定基点 ptr / heap |
| --- | --- | --- |
| 00 | 1個の失敗し得る普通の producer から受けた実結果を閉じる。 | 受理 / 受理 |
| 01 | 1個目の結果に属する責務を終えてから2個目に進む。 | 受理 / 受理 |
| 02 | 2つの独立した任意結果を持ち、各結果が実際に持つ owner をそれぞれ終える。二択の owner 自体を一つの live-root 結果に選び直さない。 | 確保結果の相関 / 受理 |
| 03 | 非循環の ordinary helper 内に、同じ取得と終了を置く。 | 受理 / 受理 |
| 04 | 一つの loop 内で取得・終了を完了し、Copy カウンタだけを後退辺に運ぶ。各反復の取得成否と終了を検査する。 | 確保結果の相関 / 受理 |
| 05 | producer の普通の by-value 結果を直接一回評価して exhaustive MATCH。 | MATCH / 受理 |
| 06 | 同じ結果を fresh local に束縛して exhaustive MATCH。 | MATCH / 受理 |
| 07 | 失敗を `Failed(u8)` の Copy 値で表す。失敗には新しい owner が無い。 | 確保結果の相関 / 受理 |
| 08 | 確保前の早期 Return は空の結果。確保後の唯一の live owner と同じ責務を二重に作らない。 | IF合流 / 受理 |
| 09 | IF の一辺は空、他方は通常 producer の呼出し。実 live root が現れる時の元は一つ。 | IF合流 / 受理 |
| 10 | acyclic wrapper が取得元の実結果を whole value で返す。 | 受理 / 受理 |
| 11 | arm を書く順を替えても、選択は実 tag。 | 受理 / 受理 |
| 12 | 終端関数に独立な Copy 引数を足しても、実 root・権限・効果を照合できる。 | 署名 / 受理 |
| 13 | 既取得の HeapArray と新しく取得し得る別値を同じ scope に置く。個別の配置と責務を持ち、片方の成否で他方を失わない。 | 受理 / 受理 |
| 14 | IF の拒否辺で incoming sum をそのまま、受理辺で処理して空を返す。main の実引数は `true` 固定で、旧13の実行時条件の代替にはならない。 | 署名 / 受理 |
| 15 | ptr側の ordinary local 直和への whole write loan と一回の replace は §§18.1c、26.7。HeapArray入り直和の貸出・参照越し全体置換は §26.26a が保留。 | replace の相関 / Deferred |
| 16 | 早期 Return の辺では実 pre-slot の grant／実配列を先に一度解放する。tail の辺だけ payload が live。 | Return / 受理 |
| 17 | consuming MATCH が普通の Copy の結果を合流させる。実 owner は活性腕の中で終える。 | MATCH / 受理 |

05・06・17は §26.9 の scrutinee と §§26.12、26.24–26 の通常の消費・結果。04 は §27.5 の一つの active loop と、閉じた反復内の known acyclic call。02、08、09、16 は二つの別の live root を競合する所有結果にする操作を含まない。§18.1e の別 origin 用の範囲制限をそれらへ広げない。08/09 の `v==0`、16 の `v==7`、14 の `false` は実際に意味検査する辺には残るが、元の main の実行値ではその枝を観測していない。90〜92は解放忘れ、同じ値の二重消費、確保失敗時の除数0の負対照で、18組に数えない。 [§§18.1a–e](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L4541-L4606) · [§§26.9–12](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L6848-L6992) · [§27.5](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L7652-L7868)

## 残る通常の合格観測

表は現行の修復行と別に数える CHECK／C17 食い違いを、仕様を満たす新規入力で確かめたもの。入力と期待はコンパイラへの投入前に固定した。全て同じ基線の普通の入口を使い、C17 の拒否では既存出力の内容の保持を観測した。左の旧番号は第26回の集合であり、上の18組の番号とは独立。 [事前期待](observations/oracle.tsv) · [固定診断](observations/c788/checks.json)

| 台帳の行 | 固定対照と必要な合格 |
| --- | --- |
| 条件付き確保の一般化、旧10 | `two-outcomes-replace`。二つの実結果を同時に保持して一方で普通の local を置換し、古い結果と現在の結果を別に処理する。独立の2回について成功／失敗4組すべての選択が適格。元と M 対照は CHECK/C17 とも `ALLOCATED-ORIGIN-JOIN-PRECISION`。 |
| 同上、旧09の直接MATCH | `direct-match`。既知直接呼出しのみで、実結果を一回 consume する。元のinline派生と M 対照は両入口で `P9-MATCH-PRECISION`。束縛経由の旧09原本と1 owner対照は両入口を通過し、GCC O0/O2の正常・初回失敗8件も成功。09直接MATCHを別の修復行に追加する必要はない。 |
| 受取拒否の一般化、旧13 | `runtime-refusal`。先の実確保の成否が本当に bool を変え、同じ incoming owner を拒否時に返す。受理時は処理を一度終え、結果側では責務を受け取らない。元と M 対照は両入口で `P13-JOIN-PRECISION`。実引数が既知の11や18組の14だけでは閉じない。 |
| CHECK／C17 の食い違い | 公開原本は bool 用最初の確保だけ失敗して後の2確保が成功すると `Take` が9を返すのに83を assert する。この合法な失敗世界があるので、元を全失敗経路に対する規範上の正例とは扱わない。 `corrected-check-c17-split` は `runtime` が真なら83、偽なら9を使う。修正版でも CHECK 0／C17 3 `P13-JOIN-PRECISION`、既存出力の内容を保持。通常入口の食い違いを示す追加1行は、この修正版を正例にできる。 |
| 旧06 | `withdraw-old` の known direct helper は一つの actual local を `Empty` で一回置換し、実旧値を非逃避で返す。新しい owner の formal は要らない。元と M 対照は両入口で `P8-SIGNATURE-PRECISION`。 |
| 旧§18.1c | `unentered-product`。old の既知 Empty と新配置の実 Full を別々に扱う。非実行 Full の全体分解は nominal 型・binding・網羅性を検査し、存在しない実 payload の生存を要求しない。元と M 対照は両入口で `P5-AGGREGATE-VALUE-UNSUPPORTED`。旧条項側の1行に置く。 |

台帳上は第26回から残る4行と、食い違い1行。09と10、13とそのbool派生、各層の到達値はそれぞれの行の試験結果として残す。上の表が示す拒否は基線の観測であって、現時点の試作や採用コードの合格を表さない。 [旧台帳](https://github.com/wakairo/NewLang_Evidence/blob/2308b7597045fbe25edeaac224dba4ff9fc34132/cycle26/c-candidate-ledger/RESULT.md) · [CHECK／C17 公開原本](https://github.com/wakairo/NewLang_Evidence/blob/608e9dc2d49c54ebcb0364cfce885d2bd3e151ad/advisor-probes/compiler-c7881021/check-accepts-c17-refuses.nl) · [§8.4](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L1507-L1536)

## 未確定の資源を同時に扱う条件

- **結果ごとの実事実。** 各実確保について、その成否・結果tag・actual payload・availability・終了責務を同じ到達辺に結び付ける。成功 payload は元の Allocation／全範囲の BackingRegion、live root と incarnation に対応する ptr、同じ governing Domain、占有範囲・貸出し・依存を一緒に運ぶ。失敗辺は新しい責務を発行せず、既に取得した他の owner の状態も保つ。HeapArray は同じ条件を一つの持ち主に閉じ込め、同じ実 owner の長さが不変である。 [§§3.2a–c](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L295-L431)
- **実引数・実効果との相関。** §13.5c に従い、全 call で actual/formal/result と途中効果を同じ到達辺に対応づける。replace 前後では旧 payload occurrence と保存先の新 current 値を区別する。place ごとの `Change`、`Reset`、`Exchange`、`EndRoot` を混同せず、各退出で実在していたものを一度だけ終える。実元や live 状態を失った `Unknown` で終端を許可しない。 [§13.5c](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L2990-L3108) · [§26.7](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L6795-L6828)
- **切れる組合せ。** 静的に確定した同じ実 tag、同じ有効な値の不変な条件、到達不能と証明した辺を使って対象となる選択肢を絞れる。明示 Return は正常合流に混ぜず、終了した owner は後で独立結果の代替としない。互いの効果と権限が独立と証明できる場合、別々の条件付き値として保存してよい。相互作用のある操作に限り両者の関係を照合すれば、明示した全状態の直積を常時持つ必要はない。テストの失敗注入が1回だけ、同じ型名、数値IDが一致、親から見ると同じ field 名、といった事実から到達辺を除かない。 [§§26.9、26.25](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L6848-L6898) · [§§27.3–4](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L7495-L7649)
- **版の外と測定。** HeapArray入り直和の貸出し等、汎用の別origin live-root結果、nested-loop production、複数ownerの任意の循環相関はそれぞれの範囲のまま。今回の18本は有限の通常合成で、個数による一律拒否を許す新しい条文は要らない。公開の基線では同時HeapArray 1〜12が0.002〜0.013秒、逐次16が0.018秒／15 MB。同時ptrの2・3は約0.003秒で拒否、逐次16は0.034秒／22 MB。拒否までの時間から、同時ptrを証明した場合の計算量は推定できない。メモリの13 MB近辺は測定器の床。 [§18.1e](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L4594-L4606) · [§34.9](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L8964-L8969) · [基線の計数](https://github.com/wakairo/NewLang_Evidence/blob/608e9dc2d49c54ebcb0364cfce885d2bd3e151ad/advisor-probes/compiler-c7881021/results/owners-alive.txt)

**§28.8 の将来の要約の下限。** 実引数と別名への前提、場所・種類ごとの完備な途中効果、結果tagと値・実来歴・責務、退出時の現在値と出力条件を相対的に伝える。今回の例は `Sealed` のときだけその実発行の owner、`Refused` のときは元の未終了の actual、`Done/Vacant` は該当する新しい責務なし、という同じ辺の関係を含む。実行時tagの存在から lender/owner 権限を追加せず、alias を代入してから無効化する。差替えで旧証明を使うなら、新しい前提と依存していた各退出・効果の保証を照合する。通常の同一単位の検査は §34.8/E8 に従い本体を利用できる。旧19定義、常時本体を遮断する測定、正式な分割・保存契約の選択は別の観測。 [§§28.8–9](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L8375-L8426) · [§34.8/E8](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L8956-L8963) · [第26回の下限と互換性](https://github.com/wakairo/NewLang_Evidence/blob/f282133b827a2c47c6dba798761a8310935bcaaa/TRACK_M_MEMO.md)

## 復元

`archive-inputs.tsv` に記した既存49入力を同じ Git blob で収録した。`sha256sum -c SHA256SUMS` と `sha256sum -c observations/inputs-before-check.sha256` で固定入力を照合。再実行はこのフォルダーの scratch コピーで `python3 observe.py /path/to/newlangc observations/replay --advisor`。対になった42本と通常入口の表を `python3 reconcile.py observations/replay/checks.json` で照合する。 `python3 observe_native.py observations/replay gcc-14` は両入口を通った固定正例だけに通常・確保失敗を実行する。
