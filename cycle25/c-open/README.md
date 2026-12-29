# 第25回のA・Bと新規入力の基線

基線は Compiler `50d290adcf5f10e3f7ff2edcc987322e85f63063`。GCC 14 Releaseの通常CLIの SHA-256 は `967d0a9b192ad43b2595e3302524ef54b213eec4dbcda97002f2d8a094ebfa0d`。

## A #2628

第24回の本体参照観測器を同じ基線に再適用して、公開固定550入力の ordinary CHECK と先行の `may_specialize` を照合した。550本（受理421・拒否129）のうち、先行の構文走査が特殊経路ありと報告した入力は0本。この標本で先行走査の除外後に残る `all->specialized` の取消しを観測しなかった。

`may_specialize` と `source_loop` は同じ3つの形選択器を呼ぶ。先行走査は各定義のsourceの構文木を、loop・貸出し・match・capture等の局所条件を持たない状態で走査する。実際の評価では同じsource上の形に、これらの追加除外条件を適用する。特殊経路の退役を決めるには、代替する普通の経路での元の到達例と、呼出し時に選ばれるbodyの全候補を照合し、局所の現在状態と退出の証拠を比較する。 [先行走査と取消し](https://github.com/wakairo/NewLang_Compiler/blob/50d290adcf5f10e3f7ff2edcc987322e85f63063/src/semantic_check.c#L23533-L23654) · [第24回の普通経路の比較](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8182441816)

## B #2611

公開 `h1` の原本は基線で通常CHECK成功、`UNENTERED-ARM` は出ない。`j == 0` のBreakだけを `j == 1` に変更すると、初回の `j / a` へ到達し、`USIZE-DIVISION-NONZERO` で終了3になった。原本に `h1(0)` と `h1(5)` がそれぞれ1を返す検査を加えた版は、strict C17を出力し、GCC14・Clang23のO0・O2で4/4実行成功。到達の違いは実入力で区別できた。第24回に開いた、受理した試行の線形証明と診断へ渡る依存の違いは残る。 [先行の試行別記録](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8182814009)

## 新規の要約測定の基線

[Mの事前固定 b4482131](https://github.com/wakairo/NewLang_Evidence/tree/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2) の正例10本・対照2本をSHA-256照合後に測定した。通常CHECKは正例6本受理・4本拒否で、受理6本のうち5本は本体非参照の試行で全定義が完結し、1本は本体を要した。拒否対照、Deferred対照はともに終了3。正例の分母は10本。観測器は第24回の固定patchを基線に再適用し、12本の通常終了値がstock CLIと一致した。 [観測器のpatchと手順](https://github.com/wakairo/NewLang_Evidence/tree/21a5384f0f6f77146ab573cf5ac21be743325583/cycle24/track-p/measurement)
