# 所有者の直和を使う独立試験の観測条件

固定の [現行規範](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md) を使い、Rが自分で本文と期待を作る。Rに渡すのはこの条件、正本、固定compilerと通常入口の機械的情報。初回は既存の本文、回帰例、実装、他Trackの判定や診断を使わない。

| 対象 | 先に固定する観測 |
| --- | --- |
| 単一loop内の確保結果の消費 | 成功した回の実ownerをその回で処理し、選ばれたCopy状態だけを後退辺へ運ぶ。全成功、初回と先行成功後の確保失敗を観測。失敗時にloop後の通常継続へ進むbreakと、関数からのReturnを別の出口として区別する。各実発行は一度処理され、確保失敗の責務は生じない。 |
| 具体直和の詰め替え | 消費した実payloadを別の適格な直和に一度だけ移す。既知の非循環な普通の値境界を通せる。実payloadのある場合と空の場合で、選択tag、値、元の実資源、終了回数を確かめる。 |
| 所有者直和を受ける二つの普通の引数 | 独立した実入力ごとのvariant、actualからformalへの対応、実終了又は移転を区別する。両成功・左右の片方の失敗・両失敗。両ownerに判別できる観測値を持たせ、同型の別元を混同した結果を成功扱いしない。 |

範囲は処理し終えたownerや選択済みの状態を扱う単一active loop、適格なconcrete sumのwhole値、各々の実ownerを独立に処理する既知ordinary direct call。混同、漏れ、消費後の再使用、貸出逃避、正常合流の可用性違反を含む形は規範上の負例。現行の位置にないfield/owner loop parameterや汎用の異起源MATCH結果はDeferredとして別に記録する。§18.1eの狭い既存live packageのlexical IF、及び§26.26aが許すHeapArrayの分岐結果は各条文の範囲に従う。 [§18.1e](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L4594-L4606) · [§26.1](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L6546-L6570) · [§§26.24–26a](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L7222-L7274) · [§§27.7–9](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L7939-L8069) · [§34.4](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L8880-L8885) · [§§34.8–9](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L8956-L8968)

- Rは入力・期待・SHA・対象版・予定の成功／失敗経路を初回実測前に自分で固定する。普通の正例は CHECK、名前付きC17、厳格C17/nativeの値・退出・確保／解放まで一致して合格。負例は通常の意味拒否と生成先の保全。内部エラー、片入口だけ受理、実行未達は該当層を個別に記録し、正例の分母に残す。構文誤りとDeferredは根拠とともに別記し、修正版は別SHAと事前期待を持つ。
- Rは原本と詳しい観測を隔離して保存し、Pには合否と最初の診断コードだけを返す。Rの本文をP側へ渡す必要が出た場合は、渡した版を公開・回帰側へ移し、次の非公開入力を独立に事前固定する。有限の試験結果は、その試験が到達した経路の証拠とする。 [開発運用 §7](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/NewLang_Project_Development_Process.md#L519-L666)
