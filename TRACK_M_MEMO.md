# Track M メモ

仕様（Pank Minus 0.7）の条文と設計の履歴から、「今の仕様で決まるか」を答えた記録。新しい規則は足していない。**独立Rは、このメモを読まない。** 引用する行番号は当時の版のものなので、節番号で探し直す。

## 第33回の引き継ぎ（2027-01-01、main `a674fc06`）

- **型の組合せ（#2662 issuecomment-8270128288、Cが正本に採用）。** 190組。許すのに断られるのは13組。道具は `cycle33_m/combos.py`。後から1つ足した：`HeapArray` と `LifetimeDomain`（`Allocation`）を並べた `struct` も§16.3.7が許すのに断られる。
- **errata E9、DI-066（PR 2666）。** `HeapArray` を持つ積と、自分へのlinkを持つ積を、別の積の field に置ける。Tの実行で漏れと誤受理が0になるまで入れない。出たら取り下げる。
- **Cの裁定待ち（#2662 issuecomment-8270278847）。** mainは受理し仕様に無い形2つ：`r@h` で内側の積を借りる、入れ子の積を `Option` に入れる。勧めは次のerrataで足す。
- **本体を開く理由の三分類（#2596 issuecomment-8270278460）。** 監査の `answered` は答えの使い回しで、`skipped:null` は比べ終えた印。「理由なし2,860件」は本体を要した数ではない。直接数えると、受理1,652本で要約1,163、本体38。済まないのは4種類（計算の答え、同じ場所の引数、linkをたどる `ptr`、条件と結果の対応）。§28.9により、要約が足りないことを理由に断らない。反例探しはF。
- **三分類の訂正（#2596 issuecomment-8270459289、Fの反例）。** 持ち主の行が要約で済むのは、中のlinkをたどらない時だけ。「使っている所に当たる」は「条件と、結果又は効果の対応」に入り、本体を開く（変種を知っている呼出しは§34.4の下限）。「中身を変えていない」は、終わりの責務を負う場所だけの印で、linkの先を含まない。
- **`if` を通す9組（#2662 issuecomment-8270309587）。** 8組は許される（同じ元を運ぶ形だけ）。span は§25.11で断る。E9には `r@h` と `Option` の2形も入れた（Cの追加の裁定 issuecomment-8270291389）。
- **§18.1e のDeferredの線（#2657 issuecomment-8270890338、Cの問い3）。** Mの答えは「外せる。意味の理由は無い」。残すのは、くり返しの仮引数、新しい発行元、消費後に戻す形の3つ。条件は、腕ごとに `ptr`・`Allocation`・`LifetimeDomain` が同じ根の物だと示すこと。次の回の候補で、仕様を広げるのでオーナーの決定が要る。道具は `cycle33_m/select_forms.py`。
- **`match` の腕で持ち主を作り直して返す3形（#2662 issuecomment-8272845473）。** 許される、下限にも入る（渡す腕が1つなので§18.1eの選択に当たらない。§§14.1、14.3、14.6、26.12、34.3〜4）。第34回の未達へ。「条件つきで作り直す」は文の上ではDeferredだが PR 2669 は受理する（Cの判断待ち）。道具は `cycle33_m/remake.py`。E9（PR 2666）は閉じてmainに入った。
- `choose` の要約には「中身を変えていない」の印が要る。持ち主を値で受けるので、今の効果の欄に出ない。
- 落とし穴：道具を `types.py` と名付けない（Pythonの標準の部品を隠し、同じ場所の道具が全部動かなくなる）。

## 開発主体の移動に伴う引き継ぎ（第32回）

- 第32回は部分採用として正式に締めた。#2660の直接端末消費と、#2661の通常列末尾の明示Returnを採用。明示Returnはe7と同じ版内と裁定し、実main `a674fc068420426734ee92a248e8a60274f27a66` で採用後のFullを確認済み。規範裁定の仕様基線は公開済み `e32956140c001e4dcfa0234479d8ddaab4a70ba9`。 [正式な締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8269486499) · [明示Return裁定](https://github.com/wakairo/NewLang_Evidence/blob/547272562a0350d981a5a726056b8aeeb7f57efd/cycle32_m/VERDICT.md#独立fの通常producerの明示return) · [採用PR](https://github.com/wakairo/NewLang_Compiler/pull/2661)
- #2657のd4/s5では、二つの正常退出それぞれで、評価した条件と実元・世代・貸出し終了・相方の終端を呼出し結果へ結ぶ。callerの端末は同じ実値・辺で確認する。関数要約の関連では、既存の本文付き受理と、本文なし・別プロセスで再生した同じ保証を別に測る。Deferredのe3と、A16/A17の追加相互作用のt2は本線の分母と区別する。 [退出と要約の裁定](https://github.com/wakairo/NewLang_Evidence/blob/26329a7cf798796f1bde2c7a79e1932edfc4860a/cycle32_m/SUMMARY.md)
- #2662は§§26.1–3の完成スカラーへのptrの値流通。通常の値返却・値matchと、§26.14a/A11のref formalのDeferredを区別する。実ptrの由来と権限の検査は現行条文に従い、実装で追加の言語選択が要る場合は別途Cへ返す。 [型受付](https://github.com/wakairo/NewLang_Compiler/issues/2662) · [行別裁定](https://github.com/wakairo/NewLang_Evidence/blob/df19eeec23ce7bb846d9900b634754b423484537/cycle32_m/VERDICT.md)

## 第32回の仕様裁定の記録

固定版 `e32956140c001e4dcfa0234479d8ddaab4a70ba9` と公開原本 `acbe556e92a86a170172242c49b6c2cc7a7bcfcc` を照合。実行時条件、短絡の形、通常helperの単一loopからの呼出し、e1/e2、d1/d2/d4、e7を現行下限内と裁定。e3の腕内生成を伴うptrの選択は明文Deferred、t2はA16と小さい再帰A17の相互作用として別行。A16/A17の追加と元の適合分母を区別する。 [行別裁定](https://github.com/wakairo/NewLang_Evidence/blob/9f9ab0a0723df0635bda0a399fcb0dac59a6e336/cycle32_m/VERDICT.md)

- **固定再現。** 実行時14組はHeapArray両入口14/14、ptr両入口0/14（CHECKのみ4）。s1–s5・t1のptrはCHECK6/6・C17 0/6。d1/d2/d4/e1/e2/e7のptrは両拒否。公開110本、新対照4本の記録を保全。助言の5選択原本は未収録。独立に書いた定数選択4/5の即時閉鎖は両入口で全受理。 [両入口の記録](https://github.com/wakairo/NewLang_Evidence/tree/fdf5f2f45a02b6eb3210918c7e99fa75401e498f/cycle32_m/observed)
- **関数要約。** 同じ到達辺で実元・世代・各責務・返り値・途中効果を対応づける。通常のraw監査で入れ子0/184、2組owner0/102、loop0/26（監査入口P13）。HeapArray loopはCopy結果7/30。合成256状態の8条件で条件付き保存量は入れ子321 B、相互依存256 B、局所終了96 B。外部writeの前後を同じ版とした対照で4通り中2誤り。本体を開かない通常のraw要約経路は未採用。 [保存・時間・反例と本番の条件](https://github.com/wakairo/NewLang_Evidence/blob/fdf5f2f45a02b6eb3210918c7e99fa75401e498f/cycle32_m/SUMMARY.md)

- **#2657の合流設計レビュー。** 二つの正常腕と各実resultを保持し、透明な移転後の直接端末を実元ごとに照合。両腕の消費後のフレームが同じ時に閉じて、次の独立選択の直積を避ける。書込み・貸出し・条件版変更や依存する複数の未消費値に旧worldを再利用しない。 [実装境界](https://github.com/wakairo/NewLang_Evidence/blob/2ffb4a111fe0500118b966a83b485b4d252d1f5a/cycle32_m/SUMMARY.md#2657の実装レビュー二つの正常腕が別の既存ownerを返すif)

- **#2660の呼出し境界。** d4/s5ではCHECKでchooserの二つの正常出口を別々に確認し、各貸出終了と実元の移転を親callへ伝える。C17の実行は `ch` 一回、返した同じ実値を `close_letter` へ一回。単一worldのsealでは二つの実元を発行できない。 [追加レビュー](https://github.com/wakairo/NewLang_Evidence/blob/26329a7cf798796f1bde2c7a79e1932edfc4860a/cycle32_m/SUMMARY.md#2660の実装レビュー選択するヘルパーと端末を別の関数で呼ぶ場合)

- **独立F/Rの規範追補。** 旧formalを閉じた後の通常producerの明示Returnはe7と同じ版内。Rの完成スカラー `u16` を指すptrを持つ `Option` の値返却・値matchと利用者宣言の具体直和は、元仕様§§26.1–3の範囲内。§26.14a/A11の直和へのref formalのDeferredと区別した。 [明示Return](https://github.com/wakairo/NewLang_Evidence/blob/547272562a0350d981a5a726056b8aeeb7f57efd/cycle32_m/VERDICT.md#独立fの通常producerの明示return) · [ptrの直和](https://github.com/wakairo/NewLang_Evidence/blob/df19eeec23ce7bb846d9900b634754b423484537/cycle32_m/VERDICT.md#独立rの完成スカラーへのptrをpayloadとする直和)

## 第31回の引き継ぎ

実main `677dd17f97d34cbd6e2dc51e4d7571594906e103`、正本blob `272bd6917caa484ad6313731e410f0375fecb49f`。公開の所有者対照80本文と長さ24本文の全行を裁定。版内の対応28組でptr16/28、HeapArray28/28（固定助言の両入口観測）。n1/n2/v9の入口差、e01の成功即Return、e03のptrの同じ元のwhole carryは下限内。異なるlive元の競合を明示Return/MATCHで選ぶptr形、非Copy所有者積のfield内包、HeapArray owner直和のloop parameterは各条文で範囲外。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8241379955) · [規範裁定](cycle31_m/VERDICT.md) · [全104行](cycle31_m/PUBLIC.tsv)

- **独立Rに渡す資料。** 正例20と負例4の形態軸だけを固定。個別の組合せ・source・期待値はRが選ぶ。公開の行別裁定と他Trackの結論を独立入力へ混ぜない。 [形態軸と件数](cycle31_m/R-AXES.md)
- **副線2の実測。** 条件1/2/4/8のJSON保存量は、独立296/363/497/765 B、同ownerの辺列挙367/525/1,599/28,539 B、同じ直列置換の順序付き292/359/493/761 B。3方式とも完全形の未証明0。共通の長さ下限だけ残すと、8条件では独立側の範囲1,024/2,048・元と終了2,048/2,048、同owner側255/256・256/256が未証明。別プロセスで再読込みした合成契約の測定。 [規模・失った事実・再実行](cycle31_m/SUMMARY-EXPERIMENT.md)
- **通常要約への統合状況。** 固定 `677dd17f` の旧名／改名各2とrelayの通常CHECK/C17は全5本受理。要約監査の対象比較0/12回答、relations空、本文なし対照は両入口 `P3-UNKNOWN-CALLEE`。旧計装は識別子依存、現 `Relation` はowner世代・長さの条件付き対応を持たない。 [通常要約の固定観測](cycle31_m/baseline-audit/results.json) · [§28.8](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L8401-L8403)
- **旧7系統の追加裁定とA12の訂正。** #2652の隔離観測は6/7。残るHeapArrayはCopy選択と実fieldの現在lenの対応による系統。有限の既知callと適格な実fieldで同じ到達辺の対応を証明できる形は§34.8/E8の下限。原本の具体構造と未実行経路は未判定のまま。k01–03は旧E2の適合分母外、現§5.2/A12では受理が意図どおり。 [追加裁定](cycle31_m/VERDICT.md#第29回の隔離7系統の追記) · [訂正した公開裁定表](cycle31_m/PUBLIC.tsv)

- **#2654の後続呼出し。** F公開例の修復後も、短絡で選んだ実packageを有限の直接callへ渡すP対照はCHECK 0・名前付きC17 4、既存出力保全。§7.4、§18.1e、§§26.1–3・26.12・26.24–26、§§34.2–3・34.8/E8の通常入口の下限に入る。各腕で直接終了する対照は通常と各確保失敗の四つをGCC strictで確認。 [追加裁定・固定対照](cycle31_m/continuation/README.md)

- **#2655の二つの空タグ。** 別の空タグを異なる実辺から持ち運ぶP対照は、§§26.1、34.4の有限な名義直和と§§18.1e、34.2、34.8/E8の通常呼出し下限内。P中間候補の両入口P13を版の残る未達に数える。 [追補裁定](cycle31_m/continuation/README.md#2655追補二つの別の空タグ)

- **C/Pank比較のPank独立採点。** 公開・封印採点で保存した11時点（9ソース）の生成C17を固定Dockerで再生成し、SHA-256が全件一致。申告長0..32の共通ホスト前提で、通常CHECKと主催者の全入力のソース証明・生成ABI照合によりA1–A5を確認した。実書込み範囲・保存バイトと、各assert・ABIの異常停止条件も照合した。生成C17に対する固定CBMCの完走は初版2/3、変更後0/3（時間切れ・SIGKILL、反例0）。ソース証明に主催者が補った根拠を含むため、元の機械検証の到達費用は実行記録で判定する。 [独立採点](https://github.com/wakairo/NewLang_Evidence/blob/38abc04e93090d6413b989a269a7c535126a38e9/cycle31/c/experiments/assurance-comparison/results/PANK-ADJUDICATION.md) · [Cの報告](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8244984054)

## 第30回の引き継ぎ

実main e165edcdaee105632f821ff88d74baec78dddc5b、正本blob 272bd6917caa484ad6313731e410f0375fecb49f。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8218907326)

- 6本の修復行を維持。単一ownerの終了委譲、a05/a06のCopy直和、a10の第2実引数由来の返却、1 active loop内のMATCH入れ子のbreak／continue／returnも下限内。現行規範・適格な負例を固定した。 [規範裁定](cycle30_m/VERDICT.md)
- 同じ実bool／tag、ownerの元・世代・現在長・責務を同じ到達辺で扱う。通常合流でA2/B4に必要な局所関係を先に保ち、要約はcallerに見えるactual・効果・各退出のpost-stateへ射影する。成功・失敗・不要の通常CHECK/C17/nativeを確認。 [意味論と土台の対照](cycle30_m/CONDITIONAL-FACTS.md)
- **副線2の保存・分離の対照。** 実試料は3条件×1 ownerで632 bytes。合成形は15点、最大16×9で10,379 bytes。別プロセスの20対照は期待に一致し、古い世代・別結果のtag・効果欠落を不明にした。現行通常CHECK/C17では本体のない呼出しを拒否し、ownedなC公開も対象外。スカラーtagだけを公開する公式C境界は別TUリンクで全3経路に成功した。 [保存・再読込みと測定](cycle30_m/projection/README.md)
- **通常CHECKの内部表現からの受渡し。** a138e84eの読取り計装で、同一到達辺のboolとOptionの選択、旧／新のaffine値、長さ8／4、旧owner終了を3条件で観測。呼出し条件付きの関係を保存試作へ射影し、別プロセスで8対照を照合。従来のaudit-summariesは4測定で空の関係を返し、実世代と一般の効果完全性の取得は未達。 [接続の固定実測](cycle30_m/projection/compiler-bridge/README.md)
- 独立Rは12正＋12負。ptrとHeapArrayで各5系統を作り、HeapArrayだけ長さ2系統を追加する。旧22本は別回帰。前回の形式開示は系統別件数のみ。 [Rの規範・規模](cycle30_m/R-CONDITIONS.md)

## 第29回の引き継ぎ

実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb`（正本blob `272bd6917caa484ad6313731e410f0375fecb49f`）で9公開例の下限と完成条件を照合。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8215553853) · [規範裁定](cycle29_m/VERDICT.md)

- **台帳の9本。** h07/m3/m4の実payload移転、m1の2引数の別終了、h09の限定lexical IF、h06/h17の直接Return/break、A2/B4のHeapArray長さの相関は全て現行下限内。9本は修復対象。通常CHECKと名前付きC17の先頭診断を再現し、既存出力の保全と未作成出力の未生成を確認した。 [公開例と実測](cycle29_m/PUBLIC-NINE.tsv)
- **独立判定。** 新規7系統の正例各1本と対応する規範負例各1本を事前に固定。合計14本。各系統の値・退出・資源経路を照合し、Pへの返却は合否・先頭コード。過去の公開回帰・開発用材料は分ける。 [Rへ渡す条件だけのファイル](cycle29_m/R-CONDITIONS.md)
- **完成条件。** 固定の版と構成で規範下限の未解決・未裁定errata・重大な保証根拠不足が0、かつ新規独立集合の全系統通過。#2628は先行走査・実体への移行・取消しを保持する現状では重大項目から外す。未到達の取消し識別、一般の到達不能、守り変更後の同等性はopen。#2270は合流後の許可根拠と公開前認証だけが残る。 `conflicting_loan` の観測は揃った。旧12件の履歴および認証の限定省略対照は既決のまま。 [#2270の条件](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8213617282) · [独立F](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8214380457)

## 第28回の引き継ぎ

保護main `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d` の正本 blob `272bd6917caa484ad6313731e410f0375fecb49f` を優先。凍結タグ `06551992` の blob は `47620ea0`。現mainで採用された §18.1e のIF例外、§3.2c／§26.26a、§34.8の限定循環とE8を照合した。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8213466957) · [規範差と裁定](cycle28_m/README.md)

- **公開18本は別集計。** ptr 8本版内・4/8、HeapArray 11本版内・11/11、両側版内8組。h09の既存未変更whole値を選ぶlexical IFは版内。h04/10/15の異起源汎用MATCHはptrから外す。Heap h08は版外受理、h11は非修飾の値constructor。h13の再帰境界はCopyのみで所有者を各activationで閉じる。 [18行の根拠](cycle28_m/PUBLIC-SCOPE.tsv) · [§18.1e](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L4594-L4606)
- **独立Rへの範囲。** 単一loopでの確保失敗break/Return、同じ実payloadを別具体直和へ全体移転、二つのby-value owner直和の個別処理は版内。選択tag・実元・値・各出口の一度の終了を観測する。Rへの引渡しは観測条件と正本、Pへの戻しは合否・診断。公開材料・後から渡した入力は独立試験の分母外。 [入力本文を含まない契約](cycle28_m/R-CONDITIONS.md)
- **要約A/B。** 通常の同一単位でA2、B2、B4は下限内、合法な確保失敗で範囲外になるB3は拒否。将来の要約にはactualと結果tag/flag、同じownerの来歴・長さ・責務、途中効果と各退出のpost-stateが要る。Bは失敗／伸長不要の同一元、成功のfreshと旧元終了を分ける。物理的な本体遮断と別プロセスの保存・読込みは別の試験。 [要約の裁定](cycle28_m/SUMMARY-FLOOR.md) · [§28.8–9](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L8401-L8426) · [§34.8/E8](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L8956-L8962)

## 第27回の引き継ぎ

基線 `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`、正本 blob `272bd6917caa484ad6313731e410f0375fecb49f`。固定助言18組の両本文を条文と照合。通常 CHECK の42本を固定 GCC 14.2 frontend で再実行し公開の終了値と一致。固定証拠には新規対照と期待、元の49入力、Git blob・SHA-256、診断、成功2本のC17と実行記録を収録。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8209664190) · [裁定と復元](https://github.com/wakairo/NewLang_Evidence/blob/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m/README.md)

- **分母。** 実 `ptr`／`Allocation`／`LifetimeDomain` の18本は現行の下限内。15番 ptr 側の一つの普通の local 直和の whole write loan・一回 replace は §§18.1c、26.7。対となる HeapArray 入り直和の同じ操作は §§3.2c、26.26a が明示 Deferred。基線の元観測 ptr 6/18・heap 17/18、版内の対応17組は6/17・17/17。ptr側の実装行は18を維持。負対照6本は別記。分母を狭める errata は不要。 [組ごとの裁定](https://github.com/wakairo/NewLang_Evidence/blob/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m/pair-scope.tsv) · [基線の診断](https://github.com/wakairo/NewLang_Evidence/blob/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m/observations/c788-pairs.tsv) · [§26.26a](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L7244-L7274)
- **残る通常入口の合格。** 旧10と旧09直接MATCHは条件付き確保の二つの観測、旧13は実行時拒否、旧06は一つの actual から旧値を返す helper、旧§18.1cは既知空旧値の非実行 payload の whole 分解。台帳はこの4行を保持。独立入力は基線の両入口でそれぞれ確保結果の相関、MATCH、IF合流、署名、whole 分解で止まる。束縛経由の旧09と独立単一owner対照はCHECK・C17・GCC O0/O2の通常・確保失敗8 nativeを確認。 [事前期待](https://github.com/wakairo/NewLang_Evidence/blob/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m/observations/oracle.tsv) · [両入口の個票](https://github.com/wakairo/NewLang_Evidence/blob/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m/observations/c788-primary.tsv) · [native](https://github.com/wakairo/NewLang_Evidence/blob/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m/observations/c788/native.json)
- **CHECK／C17の追加1行。** 公開原本は最初のbool用確保だけ失敗したケースで実 `Take` が9を返すが83を assert していた。§8.4 を満たすよう、実 bool が真なら83、偽なら9とする対照を投入前に固定。基線でもCHECK 0／C17 3 `P13-JOIN-PRECISION`、既存出力保持。元の観測値を残し、同じ入口差の有効な正例を修正版で登録できる。 [公開原本](https://github.com/wakairo/NewLang_Evidence/blob/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m/advisor/check-accepts-c17-refuses.nl) · [修正版](https://github.com/wakairo/NewLang_Evidence/blob/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m/cases/corrected-check-c17-split.pank) · [§8.4](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L1507-L1536)
- **複数の未確定 owner と将来の要約。** 各実確保の成否・tag・実root／ptr／Allocation／全範囲の backing／同じ governing Domain・availabilityと終了を同じ辺に対応させる。失敗はその確保の新しい責務なし。actual/formal/result と場所ごとの途中効果、旧/current の occurrence、正常／Return を保持。実値による到達不能の証明と互いに独立な効果で分けられる。§28.8 は呼出し側の実前提・alias、場所と種類ごとの完備な効果、退出ごとの実結果と責務・状態、差替え時に同じ実引数で依存した保証が従うことを要求する。通常の本体利用は§34.8/E8。 [下限の照合](https://github.com/wakairo/NewLang_Evidence/blob/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m/README.md#未確定の資源を同時に扱う条件) · [§28.8](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L8375-L8403) · [§34.8](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L8956-L8962)
- **片腕だけ Return する直接 MATCH。** F の `inline-return-one` は現行下限内。Full 腕は実 payload を分解し同じ root・Domain・backing を終了して `u8` を関数から返す。失敗の Empty 腕だけが `u8(0)` を正常継続へ渡す。§§26.24–25、27.3、27.9 は Return を正常結果・状態の合流から除外し、§§34.4、34.8/E8 はこの既知非循環直接呼出しと有限 MATCH を下限に置く。固定候補 `557e8443` でも両入口3 `CUSTODY-MATCH-CONTINUATION`。選択済み実装残件で errata 不要。既存18組を維持し旧09の退出別観測に置く。同候補で従来の独立7本は両入口を通過し、旧09束縛版も含む厳格C17の52経路が合格。 [F報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210699313) · [裁定と再実行](cycle27_m/supplement/README.md) · [§§26.24–26](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L7222-L7242) · [§27.9](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L8048-L8069) · [§34.8/E8](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L8956-L8962)

## 第26回の引き継ぎ

基線 `569d7452c85284e4d437b567eda9417f9938abb8`、正本 `f0aef1cd96619c6018316813dfb664e0e3ec7f3d`。Compass、Development Process、Pank Minus 0.7＋E1〜E7と公開追加、設計台帳を確認。C の規範の要約明文化と独立して、M の規範裁定・固定対照を保存した。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8206357284) · [裁定と復元](https://github.com/wakairo/NewLang_Evidence/tree/57d12ed1268b1ea120cba72bbe1f6a389901ac91/cycle26_m/judgment)

- **所有者を含む具体直和を一つの規則で判定。** §26.1 は完成した各 variant を ordinary by-value に使う。失敗し得る producer の `09_open_function`、拒否時に同じ available な実 Claim を返す `11/13`、`Broken(u8)` 又は同じ実 carrier 型を別 variant に持つ `01/03` は版内。§18.1c＋E4 の whole write helper は一つの actual place の一回の replace と旧値の非逃避で判定し、copy 引数の個数や variant 数を適格性に用いない。任意の別 origin 選択、終端後の refund、`Option<Claim>` 一般、非 Copy 直和の一般 ref formal の拡張は今回の判断の対象外。 [詳細](https://github.com/wakairo/NewLang_Evidence/blob/57d12ed1268b1ea120cba72bbe1f6a389901ac91/cycle26_m/judgment/README.md)
- **既知の非実行腕。** `e2` の `Held`／`Spare` は両方 `LifetimeDomain`、actual `Held` の空 Domain を一度終了する。非実行腕の型・網羅性と、存在しない actual payload の liveness を分ける。基線 `P3-DEAD-DOMAIN` は正例の誤診断。旧98行の §18.1c 正例も、実旧値 `No` の非実行 `Held` の whole destructuring に `P5-AGGREGATE-VALUE-UNSUPPORTED` が残る。 [固定診断](https://github.com/wakairo/NewLang_Evidence/blob/3d4b801bbbb5e1e46d486e55a5b5a5dc641ab279/cycle26_m/controls/observed/checks.json)
- **§34.8 の明文化案。** 「非循環で既知の Pank の直接呼出しについては、同じ意味的コンパイル単位で本体が利用可能な通常のコンパイルを適合判定の対象とし、その本体又は同じ判定に十分な情報を用いて下限を満たしてよい。」§28.7 の source 利用、§34.8 の限定循環と §28.9 の包装の透明性を KEEP。前回の分類 A 19件は必要な証明力の分類。本体遮断の試行を通常の適合条件に追加しない。19定義を含む元6本の通常 CHECK が全件0、C17/nativeはこの6本について再実行していない。411/421、残りは30観測／24定義。減少した16件はすべて HeapArray値渡しのB。 [19件の行き先](https://github.com/wakairo/NewLang_Evidence/blob/57d12ed1268b1ea120cba72bbe1f6a389901ac91/cycle26_m/judgment/lower-bound-19.tsv)
- **#2645 固定候補の確認。** `a11ae976` の §34.8 と E8 は、非循環の既知の直接呼出しで同一の意味的コンパイル単位の本体又は同等の情報を使えると明記。§28.8 は将来本体を渡さない方式を選んだときに、実引数・別名の前提、対象・種類・範囲を網羅した途中効果、各退出の値・来歴・責務と呼出し後の状態を検査済み情報で表すことを求める。差替え後の証明再利用は、同じ実引数・別名条件で新しい前提を満たし、依存した効果の制約と各退出の保証が従う場合に限る。通常 CHECK を通った19定義は、同じ実装の本体遮断と等価な根拠、根拠の欠落・対応違い、実装差替えを照合する回帰計画に残し、0.7 の完成行に重ねて数えない。 [§28.8](https://github.com/wakairo/NewLang_Compiler/blob/a11ae9768e69bd6bf6c2bd582bde9624d0c0af5d/docs/reference/NewLang_v0_spec.md#L8401-L8403) · [§34.8](https://github.com/wakairo/NewLang_Compiler/blob/a11ae9768e69bd6bf6c2bd582bde9624d0c0af5d/docs/reference/NewLang_v0_spec.md#L8956-L8962) · [E8](https://github.com/wakairo/NewLang_Compiler/blob/a11ae9768e69bd6bf6c2bd582bde9624d0c0af5d/docs/reference/NewLang_Minus_0_7_Errata.md#L20) · [回帰計画](https://github.com/wakairo/NewLang_Compiler/blob/a11ae9768e69bd6bf6c2bd582bde9624d0c0af5d/docs/NewLang_v0_Completion_Design.md#L56-L72) · [19定義の実測](https://github.com/wakairo/NewLang_Evidence/blob/57d12ed1268b1ea120cba72bbe1f6a389901ac91/cycle26_m/judgment/lower-bound-19.tsv)
- **位置入替え。** §§27.5–6 で同じ実責務を運ぶ source は合法。§34.9 は精度不足で必要な循環相関を失った場合の拒否を許す。実 ptr/A/D の二つの位置を固定し Copy の旗で役割を選ぶ形をCHECK／C17・通常と各確保失敗6 nativeで立証。外置きHeapArray＋予備の形式は成功時のみ旗を変え、通常と各確保失敗12 native。旧c2は第3〜5の予備失敗を実測しておらず、交換が失敗しても奇数回交換を仮定する。 [固定対照](https://github.com/wakairo/NewLang_Evidence/tree/3d4b801bbbb5e1e46d486e55a5b5a5dc641ab279/cycle26_m/controls)
- **§5.3 の対照。** 同じ合法な `-m8(1)` の結果を m8 formal に渡す正例で255、u8 formal に渡す差分で意味エラー `P3-TYPE-MISMATCH`。旧u8単項minusの `P5-EXPECTED-EXPRESSION` と旧正例も保存。 [新旧4入力](https://github.com/wakairo/NewLang_Evidence/tree/3d4b801bbbb5e1e46d486e55a5b5a5dc641ab279/cycle26_m/controls/modular) · [実行結果](https://github.com/wakairo/NewLang_Evidence/blob/3d4b801bbbb5e1e46d486e55a5b5a5dc641ab279/cycle26_m/controls/observed/modular-native.json)

- **旧 #2201 の12件。** 原本はすべて NOT_RUN。旧 LiveTail／専用 producer・known-None adopter の exact は分母外。現在の ordinary carrier は実 backing・Domain の正負と終了後の再貸出を固定試験で照合。 `wrong_raw_range/partial_issue` は正規 grant の一括発行と範囲保存の構造根拠に対応する。actual と証拠の root 対応、競合 loan の実移転境界、同じ到達 edge の相関の独立観測は通常 CHECK の拒否からは得られず、後二者は #2270 に残る。 [12行の静的対応](https://github.com/wakairo/NewLang_Evidence/blob/bc5bca80b37958a27685508bfea0459e34a65426/cycle26_m/judgment/2201-crosswalk.md)

## 第25回の引き継ぎ

C の開始 `50d290adcf5f10e3f7ff2edcc987322e85f63063` と助言原本の `27111f448b86ae82852fa2e31ecaaccdcde38d2b` は正本 blob `f0aef1cd96619c6018316813dfb664e0e3ec7f3d` を共有する。Compass、Development Process、Pank Minus 0.7＋E1〜E7、公開追加、設計台帳を照合。規範・Compiler 実装と Issue 投稿は C/P の担当。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8185993394) · [C着手](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8186087791)

- **新規事前対照。** 初版は変更前の判断とソースを保存。再照合で、§26.10 の arm は非修飾、§26.3 の式の constructor は修飾、§§19.1・27.7 の break は `break value;` と確認し、7入力の書式を別の固定版で訂正した。長さは実 owner の全体 span に §25.6 の `len` を使う。初版・修正版とも M は結果を実行・閲覧せずに事前判定。修正版の正例は10本（要約6、§18.1c とループ4）、事前拒否と Deferred が各1本。通常拒否も正例分母に残し、要約のみ、本体使用、拒否、除外を分ける。新規分の実測は runner の別記録。 [初版](https://github.com/wakairo/NewLang_Evidence/tree/daf1cd9e174b5354a3a2a215a652bd1b25036232/cycle25_m/oracle) · [再照合版](https://github.com/wakairo/NewLang_Evidence/tree/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2)
- **46観測／40定義。** 固定助言と P 公開個票を読み、L3の4定義、G12の2定義の同じ blob・定義名の再記録を除いた。先頭の理由は22要約なし、8前提、6 usize加算、4その他整数。V07/G07の5組は入力版が異なり別に数える。主な対処は19下限、19自動導出、1作者明示、1本体時の追加、0対象外。 `HeapArray` の値渡し16（13入力）を次の有限導出に選べる。C01は不透明なCへの `byte` 中継、S24は `span<…,byte>` で、先頭診断の内部表現で適合を決めない。 [40定義・復元](https://github.com/wakairo/NewLang_Evidence/tree/f433519809f2aeaf5e3044ab77cc46a537c64c4e/cycle25_m/classification)
- **残条件。** 型・mode・結果 variant の責務、実 actual／alias／固定 projection、場所と効果種別ごとの完備性、途中の無効化、正常時の定数・同じ値・局所比較を候補にした。所有者の同一領域・元の長さ、純粋性、一般の循環や数値関係は各前提から再照合。一般の公開契約・成果物形式と分割コンパイルは Deferred。§28.9 の同じプログラムの包装と、差替え後に使う証明の依存を分ける。 [将来の要約表](https://github.com/wakairo/NewLang_Evidence/blob/f433519809f2aeaf5e3044ab77cc46a537c64c4e/cycle25_m/classification/README.md)
- **§18.1c と loop 合成。** `letter_case` は、実所有者の取得・移転・保管先の更新・実旧値・成功と失敗・終了責務を一続きにした。§18.1a の独立定義には、variant ごとに実値を当てる前の条件と効果を記録し、全 actual の一致を確認する。Deposit の契約は一回の whole write replace と返した旧値。Copy 積を置く位置・owner 数・同じ live root への書込みは、貸出しを閉じて同じ実 field の元を運ぶ単一 loop の下限で判定する。一般の循環相関、入れ子、HeapArray 引数は従来の境界。 [Cの公開用原文案](https://github.com/wakairo/NewLang_Evidence/blob/d22411edcb1bcc7f2cdb199559d7d9ebf5e31a7d/cycle25_m/classification/ISSUE-DRAFTS.md)

## 第24回の引き継ぎ

基点 `a7d6f11abb83f458a0806242932b3217d4a47478`。Compass、Development Process、正本、E1〜E7、設計台帳と手順を照合。共有 GCC 14.2 Release frontend で通常 `--check` 15件を測定し、原本と照合用スクリプトを固定した。C生成、native、測定用の本体非参照入口は M では未測定。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/86f7bfa8ee97b618144004af9b9f8d24230a648c/cycle24_m)

- **本体なしで使う三欄。** 型・mode・正常 variant の責務、実引数を代入した対象と種類ごとの完備性、途中の may 効果と実領域の無効化、正常時の定数／同じ値を候補にした。空の変更要約は読取り、外部状態、確保、停止、呼出しを省く自由を保証しない。固定 field、貸出終了、現在の span の再取得、局所 guard と真の `assert` を利用者が明示できる。権限、生存、解放の責務は compiler が照合する。公開契約と真の分割コンパイルは Deferred。 [#2596](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8182375572)
- **差し替えと計測。** 同じ `Option<HeapArray<u8>>` の正常な成功 variant から解放義務は分かる。現在の領域が同じだと証明できるときは元の長さを使える。短い新領域でも解放は通り、旧長さに頼る caller だけ再照合を要する。§28.9 の同じプログラムの包装形と、実装変更時に再利用できる事実は区別する。助言試作の全定義完結は 331/421→398/421。大きい20例は0→15、callee 本体が要る呼出しを含む定義は161/1,649→46/1,649。自動で変更の影響を特定することと費用は別測定。 [#2596](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8182375572)
- **S30 の訂正。** 第23回の「必須から外す」個例から S30 自体を取り下げる。助言側の本体参照を閉じる試作は原本の定義7/7（基点・試作とも）。同じ `rejoin` の広い探索は旧版では上限拡大後3,323,018、基点で24,761。狭い探索は引き続き拒否。M の公開原本の通常 CHECK は0。古い基点で guard を入れた対照は当時の測定。A18、一般の不変条件、通常入口と監査入口の未解決事項は別。 [#2596](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8182375572)
- **ループ7形。** 同じ元の積を組み直す＋Copy counter、同じ実 ptr/Allocation/Domain の組み直し、同じ field を保つ複数 owner 積、確定 variant の非HeapArray owner 直和の whole carry は一つの active loop の下限内。固定点は積の3形に `P14-LOOP-CARRY`、直和引数に `P3-INTERNAL`。2 owner の slot 交換は source 形が合法で、公開対照はどちらも一度閉じるだけ。任意の循環相関は下限外で、現診断は `P14-LOOP-PRECISION`。nested と HeapArray の引数位置は Deferred。 [#2557](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8182374043)
- **§18.1c。** 完成した非HeapArray の実 Holding 型 → local の whole write loan → known direct の一回の実 replace → 返された old sum の exhaustive 処理。型宣言だけと完全対照に `SUM-PAYLOAD-PROFILE`。実 origin、責務、variant の旧 occurrence、callee から caller の貸出と効果を段ごとに照合する。規範・production の編集や errata は今回の対象外。既選択の下限を狭めるか、保留を選ぶか、将来の契約の表現と費用目標は C の採否。 [#2557](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8182374043)

## 第23回の引き継ぎ

基線 `ec0fd296e54facaf55a935917cab30123d6b3306`。GCC 14.2 Release frontend の `newlangc` SHA-256 `9ec5c0b9dd16fbf58eff741f6753e1a3788e551fee2ae83fec39dfa0fbf7f136`。固定例は source、replay.py、各層の終了値、診断、要約 audit を保存。実行済み対照は通常の strict C17 と GCC 14.2 O0／O2 まで。本体無しの分割コンパイル、重い原本の性能、確保失敗の注入は未測定。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/54b7e550e8c3572c1a9ba1d9ed3e6d135ebd02b4/cycle23_contracts)

- **将来の四分類。** 作者が公開する型・mode・結果variantごとの責務、compiler が導出する実引数の条件・途中効果・正常復帰の関係、適合実装がそれらから必ず使える証明力、追加推論と内部表現の自由を分ける。§28.7 の分割コンパイルは Deferred のまま。§§28.8–9 は本体無しでも同じ意味判定に必要な十分な証拠を要求できる。最初の下限の候補は固定 projection、実引数の同一性・別名、実元を保つ結果・variant、効果による失効、局所比較と直接の定数・同値。普通の契約宣言の構文と採否は C。 [#2596](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8176236642)
- **要約だけで判定した観測。** 定数 `origin` を `increment` が使う呼出しは audit 6件中1件 `answered`。実配列を置換する二段の呼出しは通常実行でき、`Exchange(t.data)` と `Change(t.touched)` は出るが `answered=0/6`。値渡し owner と結果 variant の例も native、owner を返す5件は audit で unused。出力される要約の効果、実際に要約で決まる呼出し、source を利用できない条件の三者を混同しない。 [#2596](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8176236642)
- **書き足す形と自動証明の外。** `Some` payload と実 span の長さの関係だけに頼る対照は `SPAN-ELEMENT-BOUNDS`。同じ現在の値での `if` と、真を作者が保証する `assert` は通常実行できた。check は偽で trap、assume は検査を省く。一般の反復・任意範囲の非交差・複数 owner の循環相関を自動で解くことは必須候補の外。権限、scope、live、解放の責務は常に機械で照合する。 [#2596](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8176236642)
- **S30。** 旧公開原本のCHECKは72:46 `USIZE-ADDITION-PRECISION`。加算の束縛だけでは同様に停止。64ビット幅の最大値で None を返す guard だけの対照は、二つの append を残して native 成功。この時点で通ったのは局所の上端を明示した対照。第24回の固定基点では原本自体を再確認した。A18は保留。 [#2557](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8176208534)
- **§18.1c・組み直して continue。** Owner入り sum は型だけ・inline・完全な §18.1c 対照のすべてが3:1–36 `SUM-PAYLOAD-PROFILE`。まず適格な具体型、その次に一回の実 old-value 処理、最後に known-direct helper を実証する。積の再構築と、同じ積の Copy 欄だけを変更する carry は両方 `P14-LOOP-CARRY`。無変更 carry と外に置いた積の書込みは native。実責務の同一性と包装の配置・現在値を分ける。今回の対照に errata は不要。 [#2557](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8176208534)

## 第22回の引き継ぎ

基線 `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`。Pank Minus 0.7＋E1〜E7が適合の分母。公開済み原本での採用済み追加と、追加解析の効果は別に記録する。仕様・production の変更、errata の提案はなし。 [適合側の照合](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171222835) · [要約側の照合](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171296211)

- **適合。** 同じ元の実責務を持つ積の全体分解・同型再構築・一つの active loop の `continue` は §§16.1–2、16.3.7、27.5–6、34.9 の範囲。新しい wrapper の配置と同じ実権限を分ける。§§13.8、17.4 は字句 local の `ptr` の値自体への `loan_write` を許す。§18.1c＋E4 の保管は実 local sum の whole replace 一回と実 displaced value の非逃避の返却。元の責務と全出口を照合する。 [#2557](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171222835)
- **伸長バッファ。** A4／A7／A10 は、ループの外に置いた `Text.data` を、反復で借りて新しい配列へ写し、範囲の貸出が閉じてから入れ替えて実旧値を解放する形を選ぶ。新しい確保が失敗した時はその試行で入替えがなく、既存 owner とそれまでの結果を保つ。退出で実 owner を一度処理する。真の `resize`／`realloc` と `HeapArray` を loop parameter にする選択は Deferred。 [#2557](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171222835)
- **原本。** S30 は Evidence `8465a196cd44264298e57418f4b9f7125ac7482b` の `good/S30.pank`。半角の数式診断だけで原因を決めず、同じ周の呼出しの効果・探索仕事と、A18 保留の数え上げの解析下限を分ける。G07／V07／B19 は Evidence `8d3cd31cfe51a0fb1077cfa61ec255b54d70461d` の `good/G07.nl`、`changed/V07.nl`、`bad/B19.nl`。V07 の原本の `main` 以下で値4,096個の停止があり、取消し履歴の上限だけを4倍にした版はオーナー側で通った。S30 と V07 は手を加えた対照で原本合格にしない。 [S30 の SHA256SUMS](https://github.com/wakairo/NewLang_Evidence/blob/8465a196cd44264298e57418f4b9f7125ac7482b/SHA256SUMS) · [固定の第21回原本](https://github.com/wakairo/NewLang_Evidence/tree/8d3cd31cfe51a0fb1077cfa61ec255b54d70461d) · [Cの訂正](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171064695)
- **要約。** 検査済みの契約（前提、途中の may 効果、正常復帰の関係）、不足する事実の供給元をたどる追加推論、自動証明を必須にしない一般関係を区別する。実引数・初期／事後・結果 variant・owner と scope・影響する変更を記録し、未確認の証拠を「変えない」に使わない。値の条件は普通の `if` と失敗値か、真を作者が保証できる `assert` で書ける。check は偽で trap、assume は検査を省ける。権限や生存を assertion で作れない。§28.9 の透明性により、本体に代わる情報が足りない時はより豊かな表現や本体が要る。 [#2596](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171296211)

### 第22回の理由を固定した小さい対照

固定基線の newlangc SHA-256 は `f1106c27ecebea8aea411636e7c5c007b4891cf70d8d3409d1f2cf5ba8af04b9`。`summary.nl` は CHECK 3 `SPAN-ELEMENT-BOUNDS`。`guard.nl`、`assert.nl` の check／assume、`replaced.nl` は CHECK、strict C17、GCC 14.2 O0／O2 で成功。値の照合は実行時 assertion を出した check 版による。assume も native は正常終了したが、値の確認に使う assertion はそこでも省かれる。guard の `--audit-summaries` は15 call、`answered=0`。要約のみの受理や速度は未計測。変更によって失効する事実を追う案を示した段階。 [実測と判定](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171296211)

<details>
<summary>固定した source と三つの差分</summary>

`summary.nl`

```newlang
struct Text { data: HeapArray<u8>, used: usize }

fn choose(s: span<read,u8>, index: usize) -> Option<usize> {
    if (index < len(s)) {
        Option<usize>::Some(index)
    } else {
        Option<usize>::None
    }
}

fn note(t: ref<write,Text>, index: usize) -> unit {
    store(t@used, index);
}

fn selected(t: ref<write,Text>, requested: usize) -> Option<u8> {
    let s = array_span(t@data);
    let index = choose(s, requested);
    note(t, requested);
    match index {
        None => { Option<u8>::None },
        Some(hit) => {
            Option<u8>::Some(read(element(s, hit)))
        },
    }
}

fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(data) => {
            let text = Text { data: data, used: usize(0) };
            let valid = loan_write(text) { |w|
                {
                    let s = array_span(w@data);
                    store(element(s, usize(1)), u8(61));
                };
                let present = selected(w, usize(1));
                let missing = selected(w, usize(2));
                match present {
                    None => { false },
                    Some(value) => {
                        match missing {
                            None => { value == u8(61) },
                            Some(other) => { false },
                        }
                    },
                }
            };
            let Text { data: final_data, used } = text;
            release_heap(final_data);
            assert(valid);
            assert(used == usize(2));
        },
    }
}
```

`guard.nl`

```diff
--- summary.nl
+++ guard.nl
@@ -19,7 +19,11 @@
     match index {
         None => { Option<u8>::None },
         Some(hit) => {
-            Option<u8>::Some(read(element(s, hit)))
+            if (hit < len(s)) {
+                Option<u8>::Some(read(element(s, hit)))
+            } else {
+                Option<u8>::None
+            }
         },
     }
 }
```

`assert.nl`

```diff
--- summary.nl
+++ assert.nl
@@ -19,6 +19,7 @@
     match index {
         None => { Option<u8>::None },
         Some(hit) => {
+            assert(hit < len(s));
             Option<u8>::Some(read(element(s, hit)))
         },
     }
```

`replaced.nl`

```diff
--- summary.nl
+++ replaced.nl
@@ -13,13 +13,26 @@
 }
 
 fn selected(t: ref<write,Text>, requested: usize) -> Option<u8> {
-    let s = array_span(t@data);
-    let index = choose(s, requested);
+    let index = {
+        let old_span = array_span(t@data);
+        choose(old_span, requested)
+    };
     note(t, requested);
     match index {
         None => { Option<u8>::None },
         Some(hit) => {
-            Option<u8>::Some(read(element(s, hit)))
+            match try_heap_array<u8>(usize(0)) {
+                None => { Option<u8>::None },
+                Some(next) => {
+                    release_heap(replace(t@data, next));
+                    let current = array_span(t@data);
+                    if (hit < len(current)) {
+                        Option<u8>::Some(read(element(current, hit)))
+                    } else {
+                        Option<u8>::None
+                    }
+                },
+            }
         },
     }
 }
@@ -37,13 +50,13 @@
                 let present = selected(w, usize(1));
                 let missing = selected(w, usize(2));
                 match present {
-                    None => { false },
-                    Some(value) => {
+                    None => {
                         match missing {
-                            None => { value == u8(61) },
+                            None => { true },
                             Some(other) => { false },
                         }
                     },
+                    Some(value) => { false },
                 }
             };
             let Text { data: final_data, used } = text;
```

```text
6c41df94c55cb32b4ed774113e9459089bc3cf21ca90f5e26e169e5d9f82f42b  summary.nl
3b74e8e2fb0dd6b4336ba9c71f7c3d2ef7cd41e544af1f789291b33a342f66c0  guard.nl
60d4c8924ea2520137d87771807ed3bd167809d0be474575df381295b4d84e87  assert.nl
d17ea131f304991ec51f0918463888069448fb79ded3cd6d0993b2455057649a  replaced.nl
```

</details>

## 第21回の引き継ぎ（2026-12-29 JST）

オーナーの指示で、開発主体を別の場所へ移す。Mの作業は、mainに入れる物も、審査中のPRも残っていない（2026-11-27 の下書きPR 1893 は古い版の記録で、扱わない）。下の記録は古い順で、「待ち」「未採用」と書いてあっても、この節が優先する。

### 仕様の今

- 版：Pank Minus 0.7（tag `spec-minus-0.7`＝`06551992`）。今のmainは `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`（第21回の最後の候補）。
- 正本3つ：[仕様](https://github.com/wakairo/NewLang_Compiler/blob/main/docs/reference/NewLang_v0_spec.md) 、[errataと追加の表](https://github.com/wakairo/NewLang_Compiler/blob/main/docs/reference/NewLang_Minus_0_7_Errata.md) 、[設計台帳](https://github.com/wakairo/NewLang_Compiler/blob/main/docs/NewLang_Design_Intent_Ledger.md) 。
- errata は E1〜E7、追加は A1〜A17、台帳は DI-065 まで使った。**次の番号は E8、A18（下の保留の文案が使う）、DI-066。**
- 追加（A）は、適合の分母に入れない。
- 適合の表（`fb131b48` で流し直した）：**98行中96行。** 開始時の `8df83439` は94行。分母は、E7 で99から98に減らした（達成した行が増えたのではない）。残る2行は、§18.1c（未実装）と、§5.3 の単項の `-`（正しい例は通る。誤りの例が、構文を知らないために止まり、規則の証拠にならない）。
- 1条項1例なので、「96行」は普通の書き方が全部通る意味ではない。

### 後の版へ送った物、保留の物

| 物 | 状態 | 文と理由 |
| --- | --- | --- |
| `consume_array`、callable block のsource | 後の版（オーナー、2026-12-28）。E7、DI-064 | この版では、それが要る値（Copyでない要素の固定Array）を作れない。作れるようにする版で一緒に戻す。「実装が無いから」ではない |
| A18：くり返しの関係など、4つの証明力の下限 | 保留（オーナー、2026-12-28。「この段階であせる必要はない」） | `cycle19_spec/2-numbers.patch`。採る時は台帳の番号を DI-066 以後に替える |
| `requires fn`（§20.2）、`nondiscardable struct` の公開構文、モジュール | Deferred | 旧v0に意味だけある。読み方は `git show spec-v0-draft17.49:docs/reference/NewLang_v0_spec_Draft17_49.md` |
| 動的リスト（#2480） | 方向は決定（数えない版＋`unchecked`＋書いてよい関数を並べる `by`）。未実装 | 規則の第4版、`by` の案、追補は下の #2480 の節。mainへの線は、C版の1.2倍以内と追加メモリ0 |
| 伸びる配列の `realloc`／`resize` | 将来 | `m2560/grow/RESIZE_DRAFT.md`。A10 はこれを妨げない形にした |

### 未決の点

1. **§18.1c と、持ち主の入った `struct` を組み直して `continue` で渡す形。** Pの見立ては、どちらも「持ち主がある時とない時で責任が変わる」を世界の比べに入れる仕事で、1つの設計で決めるのが安い（#2557 issuecomment-8165907347）。Mの意見は、重くても仕様を変えない。書けることが減るため。次にMが受けるなら、この設計の文が先頭の候補。
2. **`unchecked ref_from_ptr` の期限つきの決まり（DI-065）。** モジュール、別々のコンパイル、`ptr` を外へ出す形のどれかを入れる時は、先に `requires fn` か、欄を書ける関数を限る仕組みで閉じる。`ptr` を渡す再帰も後に回した。
3. **要約だけで断ってよいか（§28.9）。** 本体が手元に無い時の話で、オーナーの判断。今は、足りなければ本体を見るので、仕様の変更は要らない（#2596 issuecomment-8133799003）。
4. **A6 の未反映。** §§25.2b と 34.6 の「一般の ref parameter は Deferred」から、固定 Array への `ref` を除く直し。狭い文の直しだけ。
5. 急がない案：借りた範囲を持つ `struct`（`m2560/BORROWED_STRUCT.md`）、長さの欄とバッファの欄を1つの範囲として借りる形、HeapPrefix の第2・3段（`m2520_heap_prefix/`）。
6. v0.1の課題（着手の指示ではない）：`assert` の4状態（人かコンパイラか、保証か証明の依頼か）の整理、停止性の保証（#2560 issuecomment-8120743235。A17 の文は妨げにならない）。

`gaps.py` を `fb131b48` で流すと、実装で直す物のうち残るのは4つ：持ち主の入った `struct` の組み直し、局所の `ptr` への書込み、§18.1c の2つ。正本は #2557 issuecomment-8165907347。

### オーナーの決定で、文を書く時に効く物

- 仕様はコンパクトに。後の変更で困らないかを先に見る。まず狭く決め、問題が無いと分かってから緩める。
- 式をまとめる丸かっこは足さない。`{ }` を使う。言語で順が割れる演算の組は `{ }` を必須にする。比較の連鎖はエラー。
- 「何が正しいか」は意味論に、「どこまで証明できるか」は §34 の下限に書く。下限は、アルゴリズムの名前でなく証明力で語る。
- 忠実に実装すると著しく複雑になる所は、errataで仕様の側を直してよい。ただし理由を残し、実装の都合で弱めない。オーナーへの問いは1問ずつ。
- 狭める向きの小さい直しは、Mが進めて #2560 に記録すればよい。広げる向きはCの裁定が要る（C裁定）。
- 拡張の案には、旧v0の同じ節との対応を必ず書く。

### 置き場所

- issue：仕様と errata は #2560、適合は #2557、要約は #2596、動的リストは #2480。
- このbranchの、よく使う物：`cycle21_gaps/`（未達と `unchecked` の例。`README.md` が入口）、`cycle18_spec/`〜`cycle20_stack/`（採用した文の元）。
- 試験Bの要求と解は、公開の場所に置いていない。旧プロジェクトの共有フォルダの `v2568-b/` だけにある。試験が終わるまで中身を公開しない決まりなので、続けるならオーナーが直接移す。

## 古い引き継ぎ（2026-12-24 UTC。第8回の前の記録）

- **仕様の基点は現行 main `3205cd0e` の Pank Minus 0.7。** #2464 の回答は既選択の通常関数と R1／R4／N4 の解析下限を区切った。#2471 がその一部と有限 read-only 合流を実装し、#2472 が E1b と E4b の既選択範囲を追加で通した。 [現行仕様の入口](https://github.com/wakairo/NewLang_Compiler/blob/3205cd0e5c180273a7614c861b1bb5b40b6b82e8/docs/reference/CURRENT_SPEC.md) · [M の回答](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8008901267) · [C の採用](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8019063600)
- **E1b／R1** は §3.2a、§26.12、§27.1 を参照。束縛位置で各確保試行を評価し、その試行の実型・配置と結果を消費 MATCH に引き継ぐ。**E4b／R4** は §§26.14–17 を参照。名前付き借用 payload は腕内の read ref として元の occurrence・Domain・親貸出を保つ。**N4** は §26.13 の消費 MATCH で責務のある payload の破棄を拒否する。独立 R と F がこの三点を固定候補で確認した。 [独立 R](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8018669262) · [F の条文と実測の対応](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018977337)
- **別の形の扱いは各対照に戻って判断する。** M が既選択と答えた実 Vacant の停止は実装残件。F も既知 Empty、実 Full が確定する二 variant、複数の未消費結果、借用 ref を別関数へ渡す形で別々の停止を記録した。下記の文面の3問は引き続き、必須とする裁定が必要になった時点でオーナーへ戻す。 [M の Vacant 裁定](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8013919417) · [F の境界対照](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018977337)

## 第8回の回答（2026-12-24 UTC、#2473）

基点は main `3205cd0e` の Pank Minus 0.7。条文と履歴による判定で、コンパイラは実行していない。問1〜5に回答済み。

- **問1 · #2466 の8件の形。** 自己参照のない積に `ptr<T>` を置く形は、責務を持たない積（`ptr` だけ、`ptr`＋Copy値）ならDeferred（§16.4）、`Allocation`／`Storage`／`LifetimeDomain` を一緒に持つ積なら可（§16.3.7）。`None` で `return` し、`Some(x) => { x }` で `OneBacking` をMATCHの外へ出す形は可で、下限に入る。正常な辺が1本で元も1つなので、§18.1e が保留する「別 origin の相関」に当たらない。 [回答](https://github.com/wakairo/NewLang_Compiler/issues/2473#issuecomment-8021197339)
- **問2 · 合流後の、メモリどうしの相関。** 可。有限で循環のない分岐なら下限に入る（§§34.1、34.5、34.8）。関係式の発見は不要で、辺ごとの状態を分けたまま後の前提を確かめれば足りる。§34.2 の相関は責務の移転の行で、リンクの根拠にはしない。 [回答](https://github.com/wakairo/NewLang_Compiler/issues/2473#issuecomment-8021215751)
- **問3 · 実行時に長さが決まるリスト。** 書けない。ヒープに置ける型は Discardable に限られ（§3.2a）、個数の決まらない `Allocation` の置き場所がない。再帰は禁止されていないが、解析は下限外（§34.8）。v0の評価結果として記録する。 [回答](https://github.com/wakairo/NewLang_Compiler/issues/2473#issuecomment-8021234703)
- **訂正。** 第7回に「決められない」とした「元は異なるがすべて生きている `Some` の候補」は、下限に入ると改めた。#2433 で採った「各辺の memory の対応」の読みと整合していなかった。近似と拒否を許す文（§§18.7、27.3、27.4）は、下限を決める文ではない。
- **#2466 の範囲は確定。** Rの申告により、8件はすべてv0の範囲内。0/6 はコンパイラの未達。 [C裁定](https://github.com/wakairo/NewLang_Compiler/issues/2473#issuecomment-8021377769)
- **問4 · 実行時の長さのリストの選択肢（採否はオーナー）。** `initialize` の意味論は non-Discardable を禁じておらず、制約は #2245 で公開sourceの範囲として入った（DI-037 が保留）。制約だけを外しても、`loop` をまたぐ生存の推論と「全部終えた」の証明が残る。領域の一括解放は証明が軽くなる見込みだが、個別の解放ができない。節の数と残る壁はMの見立て。 [比較表](https://github.com/wakairo/NewLang_Compiler/issues/2473#issuecomment-8021459047)
- **問5 · 責任が関数を越える形。** `LifetimeDomain` を値で受け取って返す関数、その中でノードを1つ解放する形、`ptr` のない責務とCopy値の積は可。排他の貸出を仮引数で受ける形は、選んでいる条文がなく不可（§12.1 と §18.2 は、既に選ばれた仮引数の扱いだけを定める）。 [回答](https://github.com/wakairo/NewLang_Compiler/issues/2473#issuecomment-8021447085)

## 第7回の仕様回答と採用前の観測

- 第7回の3問に回答した。公開縮小 R1 と R4 は選択済みの解析下限内。N4 は同じ適格な sum の入口を通った先で責務の破棄を拒否する。通常関数と追加の一段の直接 helper にも、既存の契約を保つ経路がある。 [#2464 の回答](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8008901267)
- 統合候補 `9a483d43` では公開 R1・R4 と E4a が native に達し、N4 が目的の拒否に達した。実 Vacant の対照と E4b は別々の停止で、いずれも公表された形は既選択の範囲。E1b は C17 生成で停止。 [公開結果の追補](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8013919417)
- 文面の確認が要る場合を3つ残している。必須にする場合はオーナーの判断に戻す。
  1. 関数の**戻り値の数値の範囲**を呼出し側へ引き継ぐこと。凍結0.7では追加の解析精度として扱い、受理を広げる実装は健全ならしてよい。
  2. **write配列を仮引数で受けるhelper**。§18.1a の「rootの実ref」か、§25.2b・§34.6 の「一般のref／span formalはDeferred」か、文面から決められない。
  3. 段階Cで、別束縛の bool と実元の相関を追う形を、どこまで必ず受理すべきか。元の異なる `Some` の候補は、第8回に下限に入ると訂正した。使用時の安全条件と、有限な選択済み分岐で共通に保てる事実の下限は決まっている。 [段階Cの既存裁定](https://github.com/wakairo/NewLang_Compiler/issues/2441#issuecomment-7970818260) · [#2464 の回答](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8008901267)

## 第7回の引き継ぎ

基点は main `103c058dc362e74732f79d1f86017387973bcdb5` の Pank Minus 0.7。条文と履歴による判定。コンパイラの実行・実装確認は未実施。独立Rの原本と期待値は参照せず、#2416 の公開要約と縮小例を用いた。 [仕様](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/docs/reference/NewLang_v0_spec.md)

- **通常関数を一段分ける。** Copy の実 ptr は provenance を保つ。read／write は実 ref か、実 ptr と同じ Domain の範囲内の ordinary read loan を使う。write の実 access は別に照合する。元の Allocation と Domain を値で渡すと責務が移り、Domain に依存する live loan はその移動と競合する。終端側で実 Domain の排他貸出、実 root の EndRoot、空 slot から回収した元の全 raw 範囲と Allocation、各正常出口の責務を照合する。§13.5c の推移的な実引数への代入と §§18.1a、34.8 が、既知の有限・非循環な一段追加を支える。旧 Draft17.27 の forwarding 制限は当時の三引数終端 profile に結び付いていた。戻り値の適格性と scope、一般 ref formal、任意の所有権推論は別途条文を確認する。 [#2464 の回答](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8008901267)
- **R1。** §34.3 の「actual Option success binder から」だけでは手前の局所移転が明記されていない。§26.2 の具体 `Option<OneBacking>`、§27.1 の受取り、§§34.1／4／8 の実 scrutinee・affine の元・有限の実 current package を合わせると、一度確保した Option を `let` で受けて exhaustive MATCH に運ぶ公開縮小例は下限内。None には新しい責務がなく、Some では同じ元の全体を一度処理する。直後に書かれた `match` の形だけ通しても ordinary value flow の合格には足りない。 [R1 公開縮小](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-7934709071) · [§§34.3–4](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/docs/reference/NewLang_v0_spec.md#L8216-L8234)
- **R4 と N4。** §26.1 が concrete authority の payload として LifetimeDomain を選び、§34.4 がその流通・match を扱う。N4 の意図した拒否は、適格な宣言と構築・移転を通った consuming `Held(_)` で初めて確かめられる。§26.13 は Discardable を要する。消費する `Held(original)` で元の責務を処理する正例と、借用の `Held(_)`（§26.15）を区別する。公開測定の `SUM-PAYLOAD-PROFILE` は宣言での停止。R1 と R4／N4 で最初の停止点は二つあり、N4 の破棄検査は未観測。第6回 C の分母維持を支持する。 [公開測定](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-7941570098) · [第6回 C §②](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7987149104)
- **段階C。** live な link field の Copy は参照先の生存を要求しない。checked read／write は使用時にすべての実到達 `Some` で現在の元、live backing／incarnation、正確な Domain、access と scope を確認する。既知の None だけがその操作から外れる。合流で正常辺の non-Copy 可用性と、各辺の現在値・依存の対応を保つ。健全な may-set を許し、証明できなければ再貸出を拒否する。有限な選択済み分岐で同じ実元と有効な共通事実を保つことは §§34.1／3／5／8 の範囲。異なるがすべて live な候補は第8回に下限と訂正。別束縛に運んだ条件の受理精度は上記の確認事項。 [#2464 の回答](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8008901267)

## 第7回追補 · 統合候補の公開観測

- **実 Vacant に固定された R4 対照。** `P3-DEAD-DOMAIN` は既選択の解析下限の未実装。§§26.1、26.3、34.4／8 は具体 constructor と直接呼出しで運ぶ実 Ticket を追い、§§26.9–10、26.12 は現在の variant の腕にだけ実 payload を渡す。網羅性、名前・厳密型、mode・scope、静的な non-Discardable と明示処理は引き続き検査する。Vacant なら Held の実 Domain・値依存の終了条件・退出状態は生じない。§34.4 の「各 arm」と §26.23 の任意の arm fact を根拠に、証明済みの実 Vacant から Held を作らない。 [C の観測](https://github.com/wakairo/NewLang_Compiler/issues/2468#issuecomment-8010959105) · [仕様照合](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8013919417)
- **E4b の名前付き借用 payload。** §26.1 が §§26.14–16 の借用 MATCH を具体 Ticket に接続する。`Held(payload)` の binder は親の mode と実 occurrence を保つ ref。`Held(_)` は ref を作らず、どちらの借用も値は消費しない。payload を安定の証拠に使う場合、実 ptr の元の backing・current incarnation と実 governing Domain、範囲・整列・表現・access を §§3.2a、10.1 で確認する。競合する貸出を閉じてから whole sum を消費し、実 Domain を取り出せる。E4b の `SUM-BORROWED-MATCH-PROFILE` はこの入口の未実装。後続操作は非公開で未判定。 [R の観測](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8013801863) · [仕様照合](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8013919417)
- **E1b の C17 停止。** 公開縮小 R1 は 9a で native まで通った。named `Option<OneBacking>` の受取りと有限の MATCH は選択済み。独立 E1b は CHECK 0 → C17 exit 4 `V1-BACKEND-UNSUPPORTED`。公開縮小との差を作る操作・生成の原因と、E1 の対の native 一致は未確認。独立原本、期待値、P の実装資料は参照せず、コンパイラも実行していない。 [R の観測](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8013801863) · [仕様照合](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8013919417)

## 回答の要点

| 問い | 答え | 境界 |
| --- | --- | --- |
| [#2425](https://github.com/wakairo/NewLang_Compiler/issues/2425#issuecomment-7936863657)　引数のfieldから読んだポインタの先へ書けるか | 含まれる。残るのは実装 | ヒープのノードでは、関数が `s: ref<read,LifetimeDomain>` を受け取る。musl と同じ引数1個の `remque(e)` は書けない。必須にするなら意味論の選択 |
| [#2433](https://github.com/wakairo/NewLang_Compiler/issues/2433#issuecomment-7945049643)　値の範囲を合流、struct、sumを通して引き継ぐのは下限か | 入る。戻り値だけは決められない | 範囲を合成する義務は無い。後の演算の前提を辺ごとに確かめても満たす。非ゼロと除外値は、区間とは別に保つ |
| [#2439](https://github.com/wakairo/NewLang_Compiler/issues/2439#issuecomment-7970745437)　普通のloopの更新は下限か | 直接書いた7つの形はすべて入る | 「展開した版と受理が一致する」は下限を越える。実値の一致は常に必須。sumを上書きするhelperは、1回だけ `replace` して旧値を返すものに限る |
| [#2429](https://github.com/wakairo/NewLang_Compiler/issues/2429#issuecomment-7987870230)　`None` と分かっているリンクの `Some` の腕 | 可。候補0個として、行き先の生存を求めなくてよい | 省けるのは生存、Domain、値域など、値に依存する前提だけ。名前、型、網羅性、結果の型、関数定義の独立した検査、責務の収支は残す |

`None` の件の注意：「不明」と「終了済み」は候補0個と同じに扱えない。loopの入口だけで `None` という事実は、本体では使えない。印は値ではなく、到達しない腕に付ける。

## 効いた読み方

- **意味と、解析の下限を分ける。** 直接書いても関数に出しても意味は同じ（§13.5c、§18.7）。だからといって、同じ証明ができることまで下限とは限らない（§34）。#2433 の戻り値は、ここで分かれた。
- **自分の結論に対する一番強い反論を探し、答えられなければ「決められない」と書く。** #2425 では §18.1a を限定列挙と読む反論が最も強く、採用時の版が関数内の再貸出を認めていたことで退けた。#2433 の戻り値では退けられず、Cの暫定の読みを採らなかった。
- **履歴（Design Intent Ledgerと旧裁定）を読んでから答える。** 今の条文だけでは限定に見える文が、採用時には広かった例がある。
- **合格条件も問いの対象にする。** #2439 で最も役に立った指摘は、形の判定ではなく、Cの合格条件が下限を越えていたこと。
- **条件は、入口の値だけで作らない。** 本体の先の書込みが、後で読むリンクを変えることがある。
- **メモリの安全と、データ構造の整合性を分ける。** リストが壊れても安全は保たれる場合があり、それはライブラリの規約になる。

## 仕事の進め方

- 答えは「可／不可／文面の確認が要る」のどれかから始め、節番号、反対の読み、境界、入れるべき負例を書く。
- Pが並走しているときは、Cの読みと違う行だけを、全体が終わる前に知らせる。
- コンパイラは実行していない、と毎回書く。受理されるかはPとRが確かめる。
- 旧 `NewLang_M9` の全文は未確認のまま。

## #2480 伸び縮みするリスト（2026-12-24、提案・未採用）

- 共通の土台：non-Copy・non-Discardable の `NodeSet<T>` が、Domainと個数の決まらない解放の責務を持つ。`Allocation` はノードに置かない。リンクは専用型 `link<T>`。`unchecked` もfieldの隠蔽も使わない。
- 候補1（推奨）：リンクを数え、0のときだけ解放。1語/ノード、挿入・切離しで数の更新が各6回。候補2：対のリンク。追加メモリ0、1対1のつなぎ専用。
- `loop`：「このptrは集合Sの生きたノードを指す」の有無だけを追う。解放で、番地が違うと示せないptrの事実は消える。関数の要約には、返した集合がどの引数と同じかも要る。
- 弱い所：解放をまたいで外に保存したptrでの削除は不可。漏れは `close` が返す数でしか分からない。payloadはDiscardable限定。
- `m2480_model.py` は約束と完成形の動的な確認だけ（Python）。静的規則とPankコンパイラは未確認。
- `unchecked` で数える費用を消す案は、fieldの隠蔽が入った後の候補。
- 続き（接続の表・比較）：外に保存した参照は、集合内の枠ノードの `peer` リンクにすれば書ける（`m2480_slot_model.py`）。番号からO(1)で枠を引くには、集合に付ける先頭の記録（リンクの配列）が要る。
- 数えない版（`unchecked release`＋fieldの隠蔽）は土台が同じで、機構としてはこちらが小さい。採用の形は保留、試作の順は候補1のまま。弱い所は、リンクを書く関数の変更で読み直す範囲がCと同じになり得ること。
- **第2版（Fの反例5つを反映。最初の草案の `loop` 規則は使わない）：** issuecomment-8021884545 の冒頭から第2版へ案内した。所属は集合の同一性に結び、ノード全体を指すptrだけに付く。`set_link` は書かれる側の所属も要る。解放は出るリンクの数も減らす。関数の要約は5つ（5つ目は「解放しうる相手」）。`link` と `NodeSet` は型の性質 `Replaceable`（仮）を持たない。
- 教訓：完成形と動的な模型だけでは、規則の穴（余分なCopy、別の集合、フィールドのptr、集合の入替え）は見えなかった。**次の草案では、規則ごとに「これを外すと何が通るか」を自分で1つ書いてから出す。**
- **第3版（第2版の規則2〜4を置換え。#2480 の「第3版（立て方を作り直し）」）：** Fの反例6・7を受け、「消すもの」でなく「境界を越えて残すもの」を列挙する形にした。事実は所属と、補助の「別」だけ。`false` の辺で戻す規則と、`loop` に入った時の集合の同一性はやめた。再帰は範囲外。規則を足す時は「残すもの」の表に1行足し、その行の正しさを示す。
- `m2480_v3_model.py [本数] [seed] [外す規則 carry|outer|call|setlink|out]`：検査器＋実行の模型。5万本×3で違反0、規則を1つ外すと必ず違反が出る。
- 第3版へ追記：`try_add` の結果は、その時点で所属を持つ全部のptrと「別」（§3.2a）。関数の要約の3にも「この呼出しの中で加えたノードか」を足し、直接書く形と関数に分ける形をそろえた。模型も更新（外す規則に `new` を追加、`別` も実行時に確かめる）。Bの小さな検査器はS1〜S4を受理（issuecomment-8023258944）。
- 短い案2つ：`try_release` は `Released | Refused(Unmet)` を返し、`Unmet` は核の non-Discardable な積（今ある §4.3、§26 の規則で、黙って捨てる形が拒否になる）。`node_count(s)` は残り数の写しを返すだけで、所属の規則に触れない。`close` も `Empty | Left(Unmet)` を勧めた。
- 訂正：**`assert` は書き手が引き受ける前提で、`contracts=assume` では偽がUB（§8.4）。** 実行時の確認には使わず、`if` か `match` で書く。最初の草案の `assert(left == 0)` は誤り。
- **数えない版（Jojiの質問を受けて）：** `link` のフィールドに、書いてよい関数の名前を `by (…)` で並べる。規則3文。一般の隠蔽（DI-002）は不要。作者の条件は「`unchecked release(x, ending)` の時、集合の x 以外の生きたノードのどのリンクも x を指していない」の1文。並べた関数は、どの所属するptrを渡されても約束を戻す必要がある。片道のリンク（接続の表の枠）は不可。
- 採用する形の勧めを、`by` ありの数えない版に改めた。一番強い反論は、S1〜S4が離れた場所のUBになること。Debugで数える実装は §8.2 が認めている。模型は `m2480_uncounted_model.py`。

### #2480 の現在の正本（2026-12-24。Jojiの決定：言語の土台は「数えない版」に寄せる）

- **規則：第4版** issuecomment-8023686176。どの文でも事実は既定で全部消え、表の17行だけが残す。解放は `unchecked release`。第1〜3版は使わない。模型 `m2480_v4_model.py`。
- **`by` の案 (b)** issuecomment-8023686501。規則3文（射影は直接の読み書きだけで、書込みは並べた関数だけ／構築では書けず宣言の初期値から始まる／`Replaceable` でない）。
- **対のリンクのライブラリ：** リンクを書く関数を `join` の1つにすると、自分のリンクが空なら指すリンクも無いと言え、追加メモリ0・加減算0で、つなぎ忘れの解放を断れる。作者の条件は2つの見込み。速さは未測定。模型 `m2480_join_model.py`。
- **数えるライブラリ：** `point` の1つと `refs: usize = 0 by (point)`。残り数は言語に入れない。断られた結果を捨てられない形には、`nondiscardable struct` の公開構文（§4.6、Deferred）が要る。
- **将来のモジュール（Jojiの考え）：** 規則が「書いてよい関数の集合W」を使うのは1か所だけで、置き換えられる。「実際に書く関数」はコンパイラが一覧を出せるので、メンバが多くても読み直しの範囲は広がらない。
- **追補** issuecomment-8023795344：第4版と `by` の案は、これと合わせて読む（`None` の所属、利用者のsum、要ることの列、`by` の3文の直し）。Fは17行すべてを骨子に対応づけた（issuecomment-8023766638）。
- 教訓：「完成形の文はすべて表にある」を紙の上だけで言い、2つ見落とした。次は、完成形を文に分けた一覧を作り、行の番号を1つずつ書いてから言う。

### #2473 問6（同じscopeで、消費済みの名前の再束縛）

- 今の仕様は拒否。明文は §27.1a（受け手の名前は current lexical scope に fresh）だけで、§16.1 と §27.1 は同じ読み。`Consumed` は束縛の状態で、名前は空かない。
- 変えるなら改名（`region: r`）。再束縛は、Copyのフィールド（`ptr` など）が同名の時を直せない。近い裁定は #2405（改名を見送り、実利用例が出たら再検討）。台帳は未登録。

### #2480 Vの測定の後（issuecomment-8023966712、C裁定 8023979644）

- 判定は**直接書く形**で行う。`join` は移す操作が100万個で約2.7倍（Cで書いても同じ）で、線（1.2倍）を超えた。残る判定は「外して解放＋足す」の100万個だけで、Bの写しを待つ。
- **Mの見込みの誤り：** つなぎ忘れを断れるのは、誤りが `join` の外にある時だけ。S2〜S4は `join` の中の誤りになりUB。
- 間の形 `detach`／`attach`（隣を読まない）を記録だけした。作者の条件3、変更3は0の見込み。粗い測定で100万個は1.2〜1.6倍。採用も測定も求めていない。
- 教訓：安全の案を出す時は、「誤りがその関数の中に移るだけではないか」と「読取りが増えないか」を先に確かめる。

### Bの写しの後（2026-12-24 夜）

- 「誰も来ない腕の値は数えない」は表に足さない。追補A2（`None` も所属を持つ）で変更1は通る。到達しない辺の除外は §27.5（L7477）が既に許す。条件は「`loop` の計算が落ち着いた後の先頭の状態から言えること」。
- **#2486（`Option<ptr<T>>` の1語化）：仕様の変更は不要。** §26.5 が niche optimization の有無を保証しないと明記。`storage_len` で大きさは間接に見えるが、約束ではない。「番地は0にならない」は言語に書かず、コンパイラの対象の表の前提にする（番地0にメモリがある組込みの余地を残す）。生成Cは `uintptr_t` のまま0と比べる（解放済みのポインタの比較を避ける）。最初の範囲は `Option<ptr<T>>` だけ、入れ子の外側は札を残す。
- 訂正（F、issuecomment-8031424039）：来ない辺の除外は安全だが、A2の代わりにならない（`if (c) { None } else { Some(p) }` から始まる `loop` が拒否される）。本線ではA2を先に入れる。「落ち着いた状態H」の定義は issuecomment-8031383226 に追記した。

### #2491（第9回：有効な範囲を値と一緒に運ぶ。2026-12-24〜25）

- **問1** issuecomment-8038943295：16要素の上限、実行時長の `subspan`、上下限だけで足りる和と差、`>>`、固定長Arrayの確保は、仕様どおりで実装の不足。関係が要る `off + i` は下限の外だが禁止ではない。不可は、実行時長の確保、span仮引数、`struct` の中のArray、`uN` のビット演算（規定が無い）。
- **問2**：事実は「値」にだけ付け、場所に付けない（読み直したら別の値）。#2480 と違い、数の事実は後から嘘にならないので、消す表は要らない。注意は合流、`loop` の先頭、書き換わる局所だけ。容量＝初期化済み、読み書きの範囲＝span、論理長＝`subspan` の長さ。CVE-2025-9086 の形は、論理長で切った範囲を使う所だけ型で防ぎ、他は防がないと明記。
- **問3** issuecomment-8039124775：(2) span仮引数（と `Option<span>`）を先に単独で採る。(1) `Buffer<T>` は型1つと操作3つ、確保の時に全部埋める、長さは変わらない。安全の柱は「`Buffer` を含む型は参照越しに置き換えられない」。証拠の引数は0。採用はオーナーが決める。
- 件数の見込み（Vの厳しい数え方）：今7、(2)だけで8、(1)も足して10。14には届かない。投資の理由は件数でなく保証。
- 粗い測定：確保の時に埋める費用は、すぐ全部 `memcpy` する使い方で4KBが1.4倍、64KB以上で約2倍。1バイトずつ処理するなら差なし。
- 模型 `m2491_range_model.py [本数] [seed] [外す規則]`：4,000本×3で違反0。外すと必ず違反が出る。弱いのは `loopset`（本体で書き換わる局所の見落とし、17/2,000）。
- 問2の本文は issuecomment-8039126459。**#2489 の文案**（`field_name: binding_name`。`match` には及ばない、`OneBacking` には使える、`_` は入れない）を #2489 に投稿。採用はオーナー決定済みで、文案の裁定待ち。
- 次にすること：#2491 はFの反例（特に `Buffer` を含むsumの借用の `match`）とオーナーの採否を待つ。
- **案(2)の直し（Fの反例の後）：** #2491 の「案(2)の直し」が正本で、§25.11 の文案は前のものを置き換える。要素は数、`bool`、`byte` と、それだけの積・固定Arrayに限る（直和の中身が終わる反例が消える）。範囲の束縛は貸し出せない。外側が直和の形は §26.18 と要約で止める見込みで、Fの確認待ち。問2の表は3、4、5、8行目を直した。
- 案(1)の一番重い代償：`State` の中のバッファを後から確保する形（zlib `inflate.c` の窓）が書けない。
- 教訓：「持ち主は貸出中だから安全」と言う時は、直和の中身（payloadの出現）が終わる形を必ず別に確かめる。束縛そのものの `loan_write` も毎回見る。
- **旧仕様との関係（Jojiの問い、2026-12-25）** issuecomment-8048459406：実行時長の確保は Draft 17.4〜17.49 に意味だけあり（§3.2 `allocate(size, align)`、§3.3 分割、§15 動的な持ち主、§25.10 `unchecked loan_span`）、書く形は未決だった。外したのはMinusの前の17.50（2026-12-14、#2238、PR #2241、DI-035）で、理由は縮約。案(1)は旧§15・§25.10 の「全要素が常に生きている」場合。件数と順番は変わらない。非規範の `NewLang_v0_surface_Draft1(_1).md` はリポジトリに無く、未読。
- 教訓：機能の拡張案を出す時は、`git show spec-v0-draft17.49:` の同じ節を必ず先に読み、旧規則との対応を案に書く。
- **実行時長のバッファの文案（第10回の準備、2026-12-25）** issuecomment-8048882938 が正本。前の案(1) `Buffer` を置き換える。既定ゼロ埋めの `HeapArray`、埋めずに書いた所まで読める `HeapPrefix`、空の時だけ入れる `put_if_none`。Jojiは追加を許可済み、詳細はこちらで決めてよい。ただし第9回を閉じるのが先。
  - 模型 `m2491_heap_array_model.py`（6万本で違反0、規則を外すと違反が出る。緩和版の呼出し側の照合は検出力が弱い）、費用 `m2491_heap_array_cost/`。
  - 残り：CとFの確認（第10回）、`realloc` 相当の `resize`（伸ばす形は1.3〜2.8倍）、名前。
- 教訓：速さの比較は、同じ版を2回入れて測り（again）、順番を交互にする。最初の測り方では同じ版どうしで1.45倍の差が出た。
- **バッファの文案への追加（第10回の準備、2026-12-25）** issuecomment-8049495360：`capacity`、`write_at`、`unchecked read_at`、`unchecked set_filled`、`resize`。`unchecked` が引き受けるのは「もう書いた」だけで、範囲は検査し続ける。飛び飛びの読み書きはCと同等。伸ばす形は `unchecked` では速くならず、`resize` で0.8〜1.3倍。前の「1.3〜2.8倍」は小さすぎた（写し直しは1MBで約13倍）。
- 教訓：確保の速さは、直前に走らせた版の確保の状態で変わる。比べる2つだけを交互に測る（`bench_grow.c`）。
- **`realloc` の内訳** issuecomment-8049516773：後ろが空いていればその場で拡張（ふさがっていれば写しと同じ）、大きい領域は `mremap` でページの付け替え（写しの約半分の時間）。`resize` は持ち主を値で受けるので `unchecked` なしで足せる。
- **第10回（2026-12-25）**：#2491 に3つ置いた。(1) §25.11 の最終文はpatch `m2491_span_param/spec.patch`（issuecomment-8053030643、台帳は DI-049）。(2) バッファの最小形は issuecomment-8053104261 が正本：`HeapArray`、`try_heap_array`、`release_heap` と、fieldの `HeapArray` への `replace`。`put_if_none` と `push` は落とした（実際のCで、空の時だけ確保9、入れ替え・伸ばす12）。(3) Cとの接続の調査は `m2491_c_boundary/`。CからPankの入口が先。入口の関数は呼出し元が無いので、本体1回の検査だけで安全と言える性質を保つ必要がある。
- 教訓：新しい操作を足す前に、実際のCで要る場面を数え、今ある操作の条件を緩めて済まないかを先に見る。
- **第11回（2026-12-25）**：最小の `HeapArray` から `replace` を除いた仕様と台帳（DI-050）のpatchは `m2491_heap_array_spec/spec.patch`。分解と移動の責務は §16.1・§4 で足りた。新しく書いたのは、field・ref仮引数・fieldの貸出に使える型の追加と、参照越しの置換の禁止だけ。`HeapArray` を持つ積の `Option` は最初の版から外した。
- 次に `replace` を足す時の注意：呼出し後に残る「長さの事実」は、仮引数の型でなく、呼ばれた関数が実際に置き換えるかで消す。型で消すと、今書けるプログラムが壊れる。
- **第12回（2026-12-25）**：CからPankを呼ぶ入口 `export(c) fn` の文は `m2491_c_entry/spec.patch`（§31.1、DI-051）、R向けは `ENTRY_FOR_R.md`。印は `nonnull` と `cstr` の2つ。`Option<V>`（Vは数）は `const V *` を入口で1回読む形にして、内部の `Option<ref>` を増やさずに済ませた。
- 教訓：ヘッダに `[static N]` や `nonnull` を書くと、CコンパイラがNULLの確認を消す。引数の重なりは番地で比べられるので、型が違っても確かめられる（前の案は誤り）。
- 移行像の文書（`docs/NewLang_C_Migration.md`）は `m2491_c_entry/migration.patch`。写す操作は `m2491_copy_elements/spec.patch`（§25.6a、DI-052）：長さは等しいことを求め、重なりは許す。残りは (4) 埋めない確保の案の直し（急がない）。
- **#2520（2026-12-25、オーナーの追加の依頼）**：一括コピーの点検、棚卸し（`m2520_c_special/`）、埋めない確保 `HeapPrefix` の文（`m2520_heap_prefix/spec.patch`、§3.2d、DI-053。Fの反例待ち）。`put_if_none` は入れず、`fill_next` を足した。
- 教訓：ref越しの `push` のくり返しはCの3〜28倍（確認と個数の更新が残り、ベクトル化しない）。範囲を先に1回だけ確かめる形ならCと同じ。`unchecked` で確認を消すより、確認を1回にまとめる方が効く。
- 訂正：前の案の「約束を破っても範囲外は起きない」は言い過ぎ。未初期化の値は、読むたびに違う値として扱われうるので、後の確認も当てにならない。
- **Fの審査の後（#2520、2026-12-25）**：patchを当てる順は `m2491_c_entry/spec`、`m2491_c_entry/migration`、`m2491_copy_elements/spec`、`m2520_heap_prefix/spec`、`m2520_guards/spec`、`m2520_unchecked_assert/spec`（main 4be6b586）。`HeapPrefix` は伸ばさない形だけにし（DI-053）、`resize` と飛び飛びの書込みは `LATER_STAGES.md` に分けた。`m2520_guards` は「今から守ること」6つ（DI-054）。`m2520_unchecked_assert` は、1か所だけ確認を省く `unchecked assert(P)`（§8.4a、DI-055）。
- 教訓：本体を持つ操作は「何回動くものとして検査するか」を必ず書く。「inlineのブロック」とだけ書くと、ちょうど1回と読まれ、本体での解放と、1回目だけ正しい事実が通る。
- 模型 `m2520_heap_prefix/model.py`：`fill_next`、`loop` の持ち回り、`resize` を含む。4万本で違反0、`--stage 1` でも0。`f(w, w)` の事実は偶然では当たらず、`model_alias.py` で狙って確かめた。
- **第12回の結果**：`HeapPrefix` 第1段と `unchecked assert` は確定（#2520 issuecomment-8067751842、実装は第13回の候補。仕様書への反映は実装のPRと一緒）。
- **第13回の準備**：整数の3つは `m2520_integers/spec.patch`（上の6つの後に当てる。§§5.3、5.5a、5.6、DI-056、確定。実装は第13回の候補で、Fの `f2520/ints.py` 23組を必ず流す）。普通の関数で約束にできない条件の数は `m2520_requires/`：40関数中15、24題材中12以上。呼ぶ側だけの条件は11で、どれも入口で1回確かめれば済む。残りは、構造体に入れた値の約束と、呼び先の結果の範囲。
- 訂正の記録：「`u16` を15桁左へ送ると `int` をあふれる」と書きかけたが誤り（2147450880 で収まる）。Cの桁あふれの注意は、動かしてから書く。
- **第13回（#2526 の2、Cとの往復の設計表）**：材料は `m2526_roundtrip/`。芯の案は「Cの型を、名前だけで宣言する」1つで、借りる、fieldを名前で読む、持ち主として受ける、の3つがその上に乗る。並びはPankに写さず、段階1・2ではCコンパイラとヘッダに任せる。件数はVの条件の型を待つ。題材は開かない。
  - 後半（件数）：入る／止まる見込みは、今3/3、`call`＋`type` 6/5、`own` 8/6、以後 `field`・`fptr`・`slot` は1つに入る+1、止まる+0（12件、Vの1人の読み）。返ってくる番地を分けると、`call`＋`type` は5/4。土台は「持ち主を運ぶ直和とOption」で、§26.1 は `Allocation` を運ぶ直和を挙げるが、main fb4fdf46 は断る。既定は「渡したら、失敗しても渡ったまま」（書き忘れが二重解放でなく解放漏れになる側）。
- **第13回（#2531、PankからCを呼ぶ最小案の点検）**：`m2531_extern_c/`。§31.2 の下書きと反例。採用はJojiの判断の後。芯は、入口の約束を「この関数から呼ばれうるCの関数の一覧」に対して書くことと、「`ref` で渡した物の寿命を終えない、番地を覚えない」を今から厳しくしておくこと（後の持ち主の機能と衝突しない）。
  - 直し（C審査 8081493960）：同じ番地は先頭1バイトの範囲として止める。`extern(c, 綴り)`。書くだけの範囲は `HeapPrefix` から持ち主を除いた `Prefix<T>`＋結果で個数を知らせる `counts`（`fill.patch`、HeapPrefix第1段が前提、Fの再審査が要る）。
- **第13回（#2531、structの欄の補助関数）**：`m2531_fields/`。言語に足さず道具で済む。値の欄の読み書きと、固定配列の全体の写しだけ。ポインタの欄、`->`、添字つきの読取りは作らない。道具が作った関数は、6つの約束を形だけで守る。
- **第14回（#2531、§31.2 の確定文）**：`m2531_final/spec.patch`（main 926f45df）。台帳は DI-057（053〜056は文だけ確定、未実装の分に取ってある）。
- **第14回（#2533、持ち主を運ぶ直和）**：`m2533_owner_sum/`。§26.26a、DI-058。新しい規則は無く、使える型と位置を広げるだけ。`Allocation` などは元の領域との対応の検査が別なので分けた。
- **第14回（#2536、保守の実験の題材の点検）**：`m2536_bench_review/`（直しのpatchと別解）。教訓：期待値を「並びから作る」試験は、契約に無いバイトまで比べやすい。ASanは `strcasecmp` を差し替えるので、localeの試験はサニタイザー無しで流す。確保の失敗を試す時は `calloc` と `realloc` も包む。
- **第15回（#2546、版とerrata）**：`m2546_errata/`。版 `spec-minus-0.7` から main 3ec29202 までの本文の差は、追加9つと、errata 1文（消費済みの名前の再束縛）だけ。版の文だけで決まらず実装と同じ側に決めたのは、この1つ（自分の第8回の回答が元）。版の時の `.nl` 2,206本で、受理から拒否に変わった物は0。版にあるのに無い物：`<<`、`mN` の単項 `-`、§21.8 の `u8` などの名前の拒否。
- 教訓：「仕様どおり」と答える時は、明文か、似た節からの推し量りかを分けて書く。推し量りは、その場でerrataの候補に入れる。
- **第15回の続き**：E3 で見落とし。版の §5.6 の「`usize` と他の数値型の間」は、§5.1 で `mN` を含むので、`mN` を外した裁定（#2523 8080462840）は版の文を狭めている。Cが裁定を取り消し、`usize` と `mN` の変換は「版の中・未実装」に戻した（#2546 8091949941）。`mN` の代表は後で決めた文。固定幅との直接の変換は追加の候補。`s@t@x` は版が外している（§§16.4、17.1）が、`ref` で渡した中の `struct` の欄に `@` を使う形は版の中で、断られる（`m2546_errata/probes/nested_struct/`）。ブロック式の検討は `m2546_blocks/`、マクロは `m2546_macro/`。
- 教訓：裁定を本文に写す時も、版の文と一語ずつ比べる。裁定が正しいとは限らない。
- **第15回（#2548、#2547）**：差分の表の節は #2548 issuecomment-8092062665。G3（`main` の形違い）は §28.1 で正しい動き、R2 は下限の外、R3 は文が決めていない。再監査の点検は `m2547_audit/`。教訓：「変更でどの前提が失効するか」の答えは、題材ごとでなく、変更ごとに要る（別解や入れた誤りで変わる）。
- **第16回の準備（#2546、struct の範囲をCの入口で受ける）**：`m2546_struct/SPEC.md`（§31.3 の文案、未採用。台帳を足すなら DI-059）。欄は数だけ、全部を書く。教訓：要素の大きさが alignment より大きい型では、範囲が要素の途中で重なりうるので、番地の差の確認が要る。大きさと位置の照合だけでは、詰め物に隠れた欄を見逃す（`-Wmissing-field-initializers` で見つかる）。
- 再点検（2回目）：`m2547_audit/blind_answers_2.tsv`、結論は #2547 issuecomment-8092318178。教訓：契約を別の言語用に書き直す時は、「重ならない」のような、コンパイラが確かめない約束が落ちやすい。1文ずつ突き合わせる。
- 上の文案に、Fの審査を反映（照合をヘッダにも置く、確認6はすべての要素型）。今の入口は、`u16`、`u32`、`u64` の途中の重なりを確認5で止める（main 3ec29202）。実装は第16回の計画で決める。
- 第15回の独立試験で断られた12本の仕分け（`m2546_r15/`）：版の中7、追加の中3、外2、読み違い0。差分の表に無かった物は、`consume_array` が丸ごと未実装、`iN` の `<=` で変数の上限を使わない、要素の `ref` を関数に渡す形、直和を返す腕と返さない腕の合流（`pop` の形）、要素の `ref` の `match`。

## 第16回（#2560）
- 判定：`HeapArray` をくり返しの変数で回す形は外（§3.2c）、入れ子も外（§27.5）。伸びる配列への追加は、今は関数に出しても書けない。版の持ち主を同じまま回す形は版の中で未対応（`P14-LOOP-CARRY`）。
- C15の文案は `m2560/sum_ref/`。Fの審査の後、採用はオーナー。
- 借りた範囲を持つ `struct` は `m2560/BORROWED_STRUCT.md`。急ぐかは、pico の数で決める。
- 伸びる配列の2案の文案と比較は `m2560/grow/`。勧めは (イ) `replace` を先、Fの審査で穴が閉じなければ (ア)。前に書いた「(ア) を勧める」は取り消した。採用はオーナー。
- Fの審査の3点を2つの文案へ反映。payload の `ref` は、§13.5a により、束縛の scope の終わりまで生きていると扱ってよい（最後の使用までは「必須ではない」）。適合の差分ではない。オーナーへ聞く文は #2560。

## 第17回（#2560）
- オーナーが、伸びる配列の (イ) と C15 の仕様化を2つとも採用（#2136 issuecomment-8110029281）。伸びる配列は将来の `realloc`／`resize` を妨げないことが条件。追加の A10、A11 として draft PR（`claude/project-thread-az55og`）。
- (イ) は `replace` 固有の規則でなく「入替えを起こしうる操作」の規則として書いた。`try_resize` は操作の表に1行足すだけで入る（`m2560/grow/RESIZE_DRAFT.md`、未採用）。
- 教訓：将来の操作を妨げないかは、規則を操作の名前から離して書き、仮の1行を実際に足してみると分かる。
- A10、A11 は PR 2573 で main に入った（`ba1dbf77`）。台帳は DI-059、DI-060。実装は次の回。
- 教訓：Fが見つけた穴は、入替えの後に、同じ place かもしれない別の仮引数の長さの事実が残ること。事実を失わせる規則は、必ず「同じ場所かもしれない物も」と書く。模型に値の事実を入れていなかったので、自分では見つけられなかった。
- 試験B（#2568）の手引きの1回目の点検は issuecomment-8111117286。要求が届いたら、Mだけが開き、公開の場所に置かず、別の解と2回目の点検をする。
- 試験Bの要求2枚の点検：使える（#2568 issuecomment-8113993204）。点検済みの版は project files の `v2568-b/cards-reviewed.zip`（sha256 `2b290e68…805d3f`）。中身は、試験が終わるまで公開の場所に書かない。別の解は、その中の `other/`。
- 教訓：外のAIが作った隠した試験は、「要求にある上限」と「計算量」を試していなかった。正しい解が通るだけでなく、自分の解を契約ごとに壊して、落ちるかを見る。

### §18.1e の文案（2026-12-27、#2560）
- 両腕が違う持ち主を選ぶ形。文案と例は `m2560/other_owner/`。1か所の差替えで書け、新しい合流の規則は要らない。採否はJoji待ち（Cが聞く）。
- 残るずれ2つ：中で選んで片付ける関数をくり返しの中から呼ぶと断る（生の確保でも同じ。適合の残りの候補で、TとCの判定待ち）。選んだ後に `read(o@p)` で欄だけ写すと断る。
- 落とし穴：手元の `gcc` は13.3で、生成Cが止める。`gcc-14` を使う。`-Werror` は使わなかった。持ち主の欄への `loan_read(x@d)` は今は断られるので、例は分解して書く。

### 試験Bの段0をPankで書く（2026-12-27、#2568）
- 2枚ともPankだけで書けた（断られたのは2回ずつ）。安いAIの1枚目は、`assert` を6か所直すだけで隠した試験を全部通った。
- 勧め：診断をまとめて返す、証明の探索の上限（`m2568/limit.nl`）、上限の時の診断の文、`assert` の中の引き算と `len( )`（言語。文案はまだ）。
- 解は共有フォルダの `v2568-b/m-pank-stage0-do-not-open.zip`。試験Bが終わるまで、中身をGitHubにもmemoryにも書かない。

### 第18回の準備：演算子を2つ以上書ける形（2026-12-27、#2560）
- 丸かっこだけの案では、断られた15回のうち1回しか救えない（14回は `i <= n - usize(4)` の形で、AIは丸かっこを書いていない）。「計算は比較より先」で14回、Cと同じ順で15回。
- **Joji決定（2026-12-27、#2560 issuecomment-8118215312）：** 共通の順を採る。丸かっこは足さず、言語で割れる所は `{ }` を必須。比較の連鎖はエラー。`&&` と `||` の混在は通す。この形で救えるのは15回のうち13回（残り2回は丸かっこ）。文は `cycle18_spec/spec.patch`。`assert` の中の計算と `!` は答え待ち。
- 試作と測定は `m2560/operators/`。
- 落とし穴：試作の `assert` と `!` は手抜き。実装の土台にしない。
- **`!`、`assert` の中の式、商で確かめた積**（文案。`!` はJoji決定、`assert` の式を書けることもJoji決定で範囲は厳しめから、積はCの裁定待ち）：文は `cycle18_spec/spec.patch` に A13〜A15 としてまとめた。試作は `m2560/assert/`、`m2560/product/`。
- 教訓：「書ける物の一覧」で定めると、後で足しても今のプログラムは壊れない。禁止の一覧だと、書き忘れが穴になる。
- §18.1e は2026-12-27にJojiが採用。文は `cycle18_spec/spec.patch`。意味論は元の文のまま（元から「到達可能な全 world」）、条件との相関は §34.2 の下限の外。
- 自分の誤り2つ：「どちらもありうるものとして扱う」を意味論に書くのは §13.5a（近似は実装のもの）と合わない。「別々のコンパイルには署名に書く形が要る」も誤りで、§§13.5c、28.8〜9 が、署名のほかに意味の要約を渡すことを認め、本体を見た時と同じ答えを求めている。教訓：将来の心配を書く前に、§28 と §13.5c を読む。

### 再帰の下調べ（2026-12-27、#2557）
- 再帰は、仕様の外ではない。§18.1 が「禁止の規則として扱ってはならない」と書き、解析が §34.8 の下限の外。断るのは、呼出しごとに本体を検査し直す作りだと終わらないから。
- Pankに `ensures` は無い。`requires fn` は Deferred。最小の形は「署名だけから得る要約」。材料は `m2557_recursion/`。
- 直した文は #2557 issuecomment-8120491085。意味論は変えず、§34.8 の下限と「深さに上限を置いてよい」（§29）に分けた。教訓：§18.1e と同じ誤り（証明のやり方を規則に書く）をくり返した。文案を出す前に「これは意味か、下限か」を1文ずつ問う。
- A17（再帰）を `cycle18_spec/spec.patch` に足した。採用の文は「Copy の値」に `ref`、`span` も入る（§§933、1701行）ことを見落としていた。Copy と書く時は、ref／span／ptr を含むかを必ず書く。
- C裁定（2026-12-27）：仕様の文の小さい直しで、狭める向きの物はMが進めて #2560 に記録するだけでよい。広げる向きの物は裁定を求める。
- 第18回の担当：本体の再検査から離れる設計（#2567）。材料は `m2567_summary/`。適合のP（8N3MFGX5a…）と分担。私は仕様の側、Pは実装の数。
- 設計は #2567 issuecomment-8120907877 に仕上げた（Pの測定 8121424437 を反映）。次の回は、定義の証拠からCを書けるかと、1段だけ開き直す決まりを先に確かめる。
- 関数契約のメモ（Joji、2026-12-28 JST）の採否は #2567 に書いた。例は `m2567_summary/contracts/`。A17の深さはスタックの大きさでも文のまま（#2557 issuecomment-8123598084）。
- §25.11 の直しの勧めを取り下げた（#2567 issuecomment-8124020022、Cの返事待ち）。教訓：仕様をmainに合わせる前に、文どおりにした時に失う本数を先に数える。`swap(m, m)` は適合の残り。

## 第21回（2026-12-28〜、#2557、#2560）
- 未達の分け方は #2557 issuecomment-8151593370。仕様の側を直す案は `consume_array` の1つ（#2560 issuecomment-8151593993、採用ずみ）。材料は `cycle21_gaps/`。
- 教訓：1条項1例の表は「通る」を広く見せる。型（`bool`、`byte`、Array、持ち主）と場所（local、欄、要素、中身、仮引数）を掛け合わせると、すぐ見つかる。
- 教訓：断られた原本に名前を付ける前に、1か所ずつ外して原因を見る。S30 は「数の関係」と呼ばれていたが、違った。

- `consume_array` は 2026-12-28 22:26 JST にJojiが「後の版へ送る」と決定。errata E7、PR 2616（mainに入った）。
- `unchecked ref_from_ptr` の決まりの文は #2557 issuecomment-8151941425、Cの裁定は 8151960097。PR 2622（DI-065）でmainに入った。例は `cycle21_gaps/unchecked.py`。落とし穴: 1つのDomainの中で2つから選んだ `ptr` は、検査が候補を両方追うので証明できてしまう。未知の `ptr` の例には2つのDomainを使う。

## 第34回（2027-01-01〜02、#2657、#2596）
- §18.1e：許す形の一覧を、「各辺が、その辺で完結した持ち主を1つ渡す」の1つの規則に替える文案（#2657 issuecomment-8281424282、`continue` は 8281450697）。Cは採用（Fの「重大な反例なし」が条件）。文は PR 2680（errata A19、DI-067、#2670 の知らせ。`5b1a13b0` に当たる）。
- 仕様のPRは 2680（A19、DI-067）。Cの確定文（#2679 の「仕様の追加」）と同じ。mergeは本線の段と同じ時。
- `HeapArray` の仮引数（§3.2c）は今回広げない。締めでJojiに聞く物（C）。
- 根が2つ以上ある包みは、前からの下限（`if`、元のまま渡す）だけを残す（Cの裁定）。この形はmainで通る（`cycle34_m/two-roots.nl`）。教訓：「mainは断る」と書く前に、その形だけの例を流す。
- 教訓（Fの指摘）：くり返しの始めに置く仮定は、包みの中だけでなく、Domainが治める外の根も見る。
- 教訓：「元が何人か」は `Allocation`、「選ぶ前の `ptr` が使えるか」は根で数える。作り直すと、2つがずれる。
- 教訓：Deferredの文を狭める前に、ほかの節がもう許していないかを見る。`continue` の形は §27.5 の Fix が前から正しいとしていた。
- 要約の一覧の正本は `cycle34_m/SUMMARY_TABLE.md`。確かめ方：要約を「書いてある事だけを本体にした関数」に書き直し、同じ呼ぶ側で比べる（`rows.py`）。知らない値はCの関数、事実は `assert`。コンパイラを直さずに、語で足りるかが分かる。
- 排他の `ref` の仮引数は、定義が `P8-SIGNATURE-PRECISION` で断られる。Cの裁定で未達に数える。
- 落とし穴：呼ぶ側の範囲の不足が、関係の無い定義の `P8-SIGNATURE-PRECISION` として出ることがある。
- 文は凍結（Cの裁定、PR 2680 の `c6e4b3a4`）。誤受理になる読み方が見つかった時だけ変える。次は、Pの各段の候補に `cycle34_m/judge.py` を流し、負例が本来の理由で断られるかを見る。
- Pの試作（持ち主を終わらせる関数の要約を、型から書いた本体にする）に反例：終わらせる前に中のlinkをたどる関数は、先が生きている前提が要約から落ち、終わった先の読取りを `--check` が通した（`cycle34_m/ends.py`）。教訓：「効果が型で決まる」と「前提が型で決まる」は別。要約の論証は、効果と前提を分けて見る。
- 本線の最初の候補 `7af13199` は、文に合う（誤受理0、正しい例70/71。残りは外のDomainの形とくり返しの仮引数）。結果は `cycle34_m/judge-7af13199.txt`、`deep-7af13199.txt`。
- **本線と仕様は main `f0115b33`（PR 2683。PR 2680 を含む）に入った。** この版で `judge.py`（正31/31）、`deep.py`（40/40）、`loop2.py`、`ext.py`（19/19）、`extfn.py`（13/13）は正が全部通って値も一致し、誤受理0。全件CIの結果はCが見る。
- 受け取った包みから選ぶ関数の定義は「同じDomain」と仮定し、呼出しごとに確かめる。§18.1e の「定義は相対条件で検査し、実 call で対応づける」と合う。
- **第35回へ残る物**：(1) `array_element` の閉じた形。仕様に無いので、足さずに断る案Aを勧めた（`cycle34_m/OLD_ROUTE_SPEC.md`、#2596 issuecomment-8283001413。Cの裁定待ち）。`main` の結果は今の文のままでよい（断るのは実行するCだけ）。(2) §18.1e の下限の中の未達の一覧は #2657 issuecomment-8286097207。(3) 要約は、linkの先の前提（行5）を先に。
- 教訓：「旧い節番号の文を直す」と頼まれたら、その節が今の仕様にあるかを先に見る。§17.32 は旧Draftにしか無かった。
- 教訓：語で探して数える時は、利用者が自分で宣言した同じ名前を除く（`array_element` は5本ではなく3本だった）。

## 第35回の先行：関数の要約（2027-01-02〜、#2596 issuecomment-8293644092）
- 呼出しの前提の種類を仕様から並べて固定した（`cycle35_m/CALL_PREMISES.md`、#2596 issuecomment-8293683037）。P1〜P16と、引受けの Q1〜Q4。1つの前提は「何が、どれの、いつ、どの時だけ」の組。次はPとFの一覧との照合。
- 古い道の裁定は案A（`array_element` は足さず断る）。仕様の本文の直しは無い。errataの知らせの2行は `cycle34_m/OLD_ROUTE_SPEC.md` の0節。実装のPRに同梱する。

### 第35回（2027-01-02〜）

- 前提の照合は済み（#2596 issuecomment-8293849195）。数・長さ（P11、P12）は仕様が前提にしないと決めていて、P15は型で決まる。`assert` は人の約束として記録する。P5は別件。
- #2688：`HeapArray` をくり返しで運ぶ §3.2c の文案（issuecomment-8297922398）。意味の規則は足さず、Deferred の1語と §34.9 の下限だけを直す。
- #2687：持ち主と `ptr` が持つ事実の一覧は `cycle35_m/OWNER_FACTS.md`、例は `facts.py`。読み書きの権利は `ptr` という値も持つ。§10 に書かれていないので、補う案を出した。
- 仕様のcommit（A20、E10、DI-068）はmainに入った（足した18行が全部 main `5c39e197` にある）。元のmboxは消した。
- #2596：要約の分類表は `cycle35_m/CLASSES.md`（43行。契約0、未解決0。ただし本体を消した版では未測定）。芯は「数は実行時に戻せる、権利は戻せない」。次の番号は E11／A21／DI-069。
- #2596（2回目）：Pの「本体なしの版」の測定を分類表に足した。47行。失う64本のうち47本は権利で、語が要る。数は14本とも呼ぶ側の `if` で通った。数の語は「出口ごとの場合＋2つの名前の差」の1つにまとめる案（未実装、未測定）。落とし穴：重なりで断る呼出しは、先に「どう重なってもよい版」が無いと `if` でも通らない。
- #2596（3回目、独立Rの後、issuecomment-8302083116）：変数を指す `ptr` を関数の中で `loan_read_ptr` する形は、意味は正しいが §34 の下限は「書いていない」。2つの変数から選んで借り直す形は §34.1・§34.3 の下限に入り、版の未達。分類表に行33、34を足して49行。例は `cycle35_m/local_ptr.py`。
- 第36回へ：2つの変数から選んで借り直す形は候補の先頭（仕様は変えない）。関数の中で借り直す形は、許すかをオーナーに聞く（Cの勧めは「許す」）。文案は `cycle35_m/LOCAL_PTR_SPEC.md`、差分は `local_ptr-spec.patch`（未採用）。採る時は A21、DI-069。許されたら、差分にerrataの記録と台帳を足して、実装のPRに同梱する。
- 第35回で残る物：分類表の「語」33行のうち29行は、コンパイラが作れるか未確認。数の語を1つにまとめる案は未実装。

## 第36回の前の先行着手（2027-01-02、#2596）

- 入口は `cycle36_m/README.md`。未確認の行は29から16へ（`cycle35_m/CLASSES.md`）。行33はオーナーの決定で「今は断る」。行35（固定 Array の要素の `ref`）は「約束の未達」（はじめ「書いていない」としたが、errata E4 と §18.1a を見落としていた。**仕様の判定では、本文だけでなく errata の表も見る**）。
- 次は #2698（v0.1の準備、判断点4つ、机上の3題、A6の範囲）。

## v0.1の準備（2027-01-02、#2698）

- 例と文案は `v01_records/`。結論：足すのは §28.8 の1段落だけ。新しい仕組みは要らない。**Cが採用ずみ。** 下書きのPR #2700 に、§28.8（A21、DI-069）、`ref` の仮引数の範囲（E4、A6）、§34.8 の1文（E11、DI-070）を入れた。第36回の開始までmainへ入れない。次の番号は E12、A22、DI-071。
- 覚えておく例：`same.nl`。記録の字が同じでも、長さを保つ版と壊す版がある。記録が同じ事を、約束が同じ証拠にしない。
- Bの差替えの対照63問を規則と照らした（#2677 issuecomment-8304209203）。教訓：網羅の一覧は、仕様の名前（`Change`）でなく、記録が使う名前（`Exchange` が別にある）で数える。
- Fの確かめ（#2698 issuecomment-8305178757）を PR 2700 に入れた。**教訓：Cの関数は中で入口を呼び戻せるので、「呼びうるCの名前」は記録だけでは網羅できない。** 人の約束は上からも下からも届く。Cの裁定待ちは、`Allocation` などを持つ積への `ref` を実装の未達と数えるか。

## 第36回（2027-01-02、#2596、#2698）

- v0.1の出発点の仕様は独立したcommit `ab8e5c82`（PR 2706、mainに入った）。DI-071 は PR 2707。次の番号は E13、A22、DI-072。
- 要約の分類の正本は `cycle36_m/five/TABLE.md`（50行、5列）。最後のmain `daaf8415` で、成立28、試作だけ10（4 7-2 10 11 12a 12b 14b 22 30 32）、`if` で戻す4、対象外4、未確認4（6-1 17 18 19-2）。数の正本は #2596 issuecomment-8316079148。
- 行13-1、13-2、14a、19-1の候補（`9cd6b93f`）は `cycle36_m/five/ways.patch`（語A `3b49c96b` の上、順3に入る見込み）。重なり方の確かめを1つずつ外した結果は `five/cuts/`。限り：別々のコンパイルでは、呼ばれた時に作る形は使えない。
- **教訓1**：行6-1の試作は、約束が嘘だと呼ぶ側で分かる形を通してしまい、取り下げた。見つけたのは乱数ではなく、既存の試験。「成立」と書く前に全部の試験を流す。
- **教訓2**：本体なしの版が落ちたのを、比べる道具が「受理」に数えていた。終了コードが0〜4の外なら、別に出す。
- **教訓3**：定数の道だけの乱数は、重なり方の守りのほとんどに気付かない。番号の分からない要素、3つの引数、別の欄を手で作って、初めて気付いた。
- **教訓4**：「試作だけ」「未確認」の印は、mainが進むたびに流し直す。行8-1と35は、もう成立しているのに古い印のまま1度報告した。
- **教訓5**：patchを当てた後、当たった事を確かめてから組む。`git apply` が黙って失敗し、本体なしでない版を本体なしと思って測った。
- **次の回の最初**：入口は `cycle36_m/next/README.md`。1つ目は時間の直し `told-again.diff`（1.54倍から約1.2倍、F・Tの審査はまだ）。2つ目は、範囲を関数へ渡すと長さが伝わらない未達（`span_length.nl`、ふつうの版も断る）。その後、行4と22、数の7行を1つの語で。
- 仕様の読み（C可）：`Allocation` と `Storage` を別々の仮引数で受ける形は0.7の範囲外（§24「一般の raw Storage formal／call はここでは選ばない」）。**次の回に、§24の「ここでは」をはっきりさせる1文の文案（E13の見込み）をMが書く。** 診断は「`OneBacking` か、2つを持つ積を1つ渡す」と案内する。例は `cycle36_m/five/pair/`。
