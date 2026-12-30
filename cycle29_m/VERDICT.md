# 第29回 Track Mの裁定

基線は実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb`、tree `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2`。現行正本のblob `272bd6917caa484ad6313731e410f0375fecb49f` は第28回と同一。公開9例は適合台帳の「修復対象」に置く。開発の再現・修復対照に用い、独立判定には [R向け規範と規模](R-CONDITIONS.md) の新作を使う。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8215553853) · [現行規範](https://github.com/wakairo/NewLang_Compiler/blob/4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb/docs/reference/CURRENT_SPEC.md) · [前回の裁定](https://github.com/wakairo/NewLang_Evidence/tree/9b8037435f46e76c42dfb61a6a8acc29c562afbf/cycle28_m)

| 公開例 | 規範上の期待と根拠 | 通常入口の先頭診断 |
| --- | --- | --- |
| h07 | 受理。早期のCopy理由と空の確保失敗を区別し、成功だけが唯一の実ownerを別の具体直和に移す。新たな異起源選択はない。§§26.1、26.3、26.12、27.9、34.4、34.8。 | `RESULT-MATCH-CONTINUATION` |
| m3 | 受理。同じ具体直和への詰め直しは、消費した同じ実payloadの一度の移転。通常の引数と結果を使う。§§26.1、26.3、26.12、26.24–26、34.4、34.8。 | `TRANSPORT-DEFINITION-PROFILE` |
| m4 | 受理。別の具体直和への詰め替えでも同じ実payloadの責務を維持。名義型の違いは元の資源の違いを意味しない。§§26.1、26.3、26.12、26.24–26、34.4、34.8。 | `P8-SIGNATURE-PRECISION` |
| m1 | 受理。二つの普通のby-value引数の資源を実引数に対応させ、各元を別々に終了。個数による除外は規範にない。§§26.1、26.24–26、34.3–4、34.8。 | `P8-SIGNATURE-PRECISION` |
| h09 | 受理。二つともlexical IF前にAvailable、通常tailで選んだwhole値を変更せず返し、他方はその腕で終了。現行§18.1eの限定が働く。汎用の異起源MATCH値選択はDeferred。§§18.1e、26.1、27.3–4、34.2。 | `P8-SIGNATURE-PRECISION` |
| h06 | 受理。成功回の責務を全て終了し、Copy状態を後退辺へ渡す単一ループ。失敗側のReturnは関数退出、完了側のbreakは通常継続。§§26.9、26.24–26、27.5–9、34.8–9。 | `CUSTODY-MATCH-CONTINUATION` |
| h17 | 受理。成功回の責務を全て終了し、Copy状態だけをcontinue。失敗時はMATCH腕からbreakしloop後の継続へ移る。§§26.9、26.24–26、27.5–9、34.8–9。 | `CUSTODY-MATCH-CONTINUATION` |
| A2 | 受理。既知の実Copy条件で長さ8の実HeapArrayが残る。選択後に新たに借りるspanで添字6が成立。§§3.2c、13.5c、25.9、27.3–4、34.1、34.7–8/E8。 | `SPAN-ELEMENT-BOUNDS` |
| B4 | 受理。同じwhole結果の成功boolとdataを対応づける。成功腕の各退出で長さ8、添字6が成立。失敗腕では読まない。成功が無変更も含む一般の場合は別の前提が必要。§§3.2c、13.5c、25.9、27.3–4、34.1、34.7–8/E8。 | `SPAN-ELEMENT-BOUNDS` |

負の切り分けには、責務漏れ、消費後の再利用、二つの起源の誤った引渡し、各退出での未終了、短い元を返した合法な確保失敗での添字6などを使う。各負例は意図した規範違反で止め、生成先を保全する。現行下限内にあるA2/B4は通常の本体付きCHECK/C17で先に成立させる。本体なし要約の試作は別の観測とする。 [§18.1e](https://github.com/wakairo/NewLang_Compiler/blob/4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb/docs/reference/NewLang_v0_spec.md#L4594-L4606) · [§26.1](https://github.com/wakairo/NewLang_Compiler/blob/4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb/docs/reference/NewLang_v0_spec.md#L6546-L6570) · [§§27.7–9](https://github.com/wakairo/NewLang_Compiler/blob/4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb/docs/reference/NewLang_v0_spec.md#L7939-L8069) · [§§34.8–9](https://github.com/wakairo/NewLang_Compiler/blob/4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb/docs/reference/NewLang_v0_spec.md#L8956-L8968) · [A/B下限と負例](https://github.com/wakairo/NewLang_Evidence/blob/9b8037435f46e76c42dfb61a6a8acc29c562afbf/cycle28_m/SUMMARY-FLOOR.md) · [切り分けの実測](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8214048286)

## 公開9本の再測定

[Pが固定した第28回候補](https://github.com/wakairo/NewLang_Evidence/tree/26845585da67a6af0c76ba994b09f7eb7dcdc3f9/cycle28/p-unentered-owner-call)のGCC 14.2 Release frontend-onlyのCLIを再使用。候補 `acff12aa765420b011900b53b6de1640e75525fa` と実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb` のtree差は `docs/NewLang_v0_Completion_Design.md` のみ。CLI SHA-256は `7dbaee86be93f2cbd02f871bfe18dc3f2ef8b8ea90bca3546fddc9a751f149a6`。同一ソース版の既存バイナリによる測定で、実mainの新規ビルドは行っていない。 [公開原本のSHAと結果](PUBLIC-NINE.tsv)

各固定入力を `newlangc --check INPUT` と `newlangc --emit-c17-to OUTPUT INPUT` で走らせ、C17は既存の目印ファイルを指す場合と未作成のパスを指す場合を別に試した。全27回が終了3。同一入力の先頭診断は三呼出しで一致した。既存ファイルのバイト、inode、mtimeは全9件で保全し、未作成パスには出力しなかった。実行は全例で未到達。経路の独立判定は別に行う。

## 完成判定と「重大」

時点、採用tree、Pank Minus 0.7＋errata、通常の提供構成を明記する。仕様の下限内の反例、未裁定errata、重大な保証の未確認を各0とする。事前固定した7系統・14本文を独立に一回全て通す。未達なら対処後に同じ規模で新規集合を固定して再試験。規範が明示的に許容する精度不足は根拠を記録する。Deferredは版の分母の外に置く。完成後に必須の反例や重大な未確認が判明したときは当該版の公開保証を更新する。 [現行完成設計](https://github.com/wakairo/NewLang_Compiler/blob/4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb/docs/NewLang_v0_Completion_Design.md)

**重大**は、対象構成の普通の利用で到達するか到達を排除できない経路が、公開判定または出力に不可欠な安全の根拠を担い、その根拠を独立再現又は閉じた構成不変条件でまだ説明できないものとする。不正なowner移転や生存・領域・結果の来歴を誤って正当化し得るかを評価する。現在のガードで適用外が保守的に実体側へ流れると具体的に説明でき、残る問いがその守りの冗長性や統合後の性質である場合は、未確認を保全して現行版の重大項目から外せる。

- **#2628は現行の守りを維持する限り、完成を止める重大項目に入れない。** 先に全非foreign登録bodyの全構文ノードを走査し、実選択と同系の三つの特殊loop形を見つけると、通常の要約判定による受理を始めず実体検査へ回す。登録済みbodyの使用・選択順を確認した。選べる二種類の合成bodyは固定形のcall・値関係だけでloopを作らない。万一試行中に特殊形が立った場合にも `all->specialized` が候補の受理を消去し、wide・到達注意を戻し、一時要約を公開しない。第25回の48比較では特殊経路98回、通常要約試行内の突入0回。公開550本は先行走査の該当0件。「通常入口の防御と実体側への移行を説明できる」が裁定範囲。全入力での到達不能証明、取消しの単独識別、特殊経路退役後の同等性は未確認かつopen。普通の入口での迂回、合成bodyが新たなloopを作る変更、先行走査または取消しの撤去があれば再裁定する。 [実選択](https://github.com/wakairo/NewLang_Compiler/blob/4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb/src/semantic_check.c#L17296-L17325) · [登録と入口](https://github.com/wakairo/NewLang_Compiler/blob/4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb/src/semantic_check.c#L26264-L26323) · [先行走査と取消し](https://github.com/wakairo/NewLang_Compiler/blob/4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb/src/semantic_check.c#L24812-L24942) · [循環用合成](https://github.com/wakairo/NewLang_Compiler/blob/4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb/src/function_body.c#L84-L102) · [summary用合成](https://github.com/wakairo/NewLang_Compiler/blob/4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb/src/told_call_internal.h#L43-L104) · [独立F](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8176272659) · [第25回の観測](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8187829483)
- **#2270は重大2条件を維持。** (1) 合流後に許可判断まで実worldと入力辺の根拠が保たれるか、又は代表値を許可へ使わないこと。固定の異なる腕と履歴の拒否を `foreign_world` に照合する。(2) 公開前の認証は、通常結果、world相対結果、早期退出、合流結果の実経路を有限の表にし、必要な検査の省略を各対照が検出すること。Fは1つの `grant_result` 対照でC17の拒否を観測済みで、他経路への一般化は保留。 `conflicting_loan` は所定のlocal/transitと両入口で元の状態・出力の独立証拠が揃った。旧固定12件 `NOT_RUN` は履歴のまま。既決の終了線を広げない。 [固定された条件](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8213617282) · [独立Fの観測](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8214380457)
