# #2630 独立対照の固定

親候補 `56bbd418724dc7d40636aac87a86bb4fe2e93918`（tree `f717033ed1e2bf746b0bc2a06ac400ab76ff886f`）。対象 `5eca7408beddb948214dd2619b5d8fd08700aa7b`（tree `f83570124fca32356dac983be313c82430c2b003`）。この入力と判定を候補に流す前に固定する。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8176683710)

§27.5のtransformed carryでは実Domainの同一性と新しいwrapperを分け、§27.6の全到達Continueで外側のnon-Copyの状態とscopeを保持する。Break／Returnは各出口で実責務を一度処理する。二周目のCopy欄は入口や他のContinueの値をそのまま使わない。§34.9のsame-origin下限と狭い候補の対象を区別する。

Cの原本と外側配置の対照は、公開アーカイブの `cycle22/c-conformance` から変更せず取得。Mの別の二引数版も全体を変更せずに境界参照として収録。 `oracle.json` は独立対照の規範上の値と候補境界での予想。 `boundary` は保守的な拒否や下限外の観測を範囲内の誤りと数えない。外側だけの正常な借用を伴う合法例が通らない場合は、その境界を明記する。否定例は拒否地点を確認し、構文段階だけの拒否を責務検査の証拠に数えない。 [Cの公開原本](https://github.com/wakairo/NewLang_Evidence/tree/4ea9436dcdbcc645793f8a6137719805403d2dec/cycle22/c-conformance) · [Mの比較](https://github.com/wakairo/NewLang_Evidence/tree/54b7e550e8c3572c1a9ba1d9ed3e6d135ebd02b4/cycle23_contracts)

通常CHECKと名前付きC17生成の両入口、拒否時の既存と不在の出力先、正例のGCC厳格C17 O0/O2を比較する。所有者の別Domain、複数ownerや借用の境界を分離する。実資源は元のgoverning Domainを使う正例と失敗注入で確認する。 #2628 の独立固定を再実行し、二つの特殊ループ要約判定を照合する。実装の改変、merge、CI起動は行わない。
