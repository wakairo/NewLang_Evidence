# 第25回のA・Bと新規入力の基線

基線は Compiler `50d290adcf5f10e3f7ff2edcc987322e85f63063`。GCC 14 Releaseの通常CLIの SHA-256 は `967d0a9b192ad43b2595e3302524ef54b213eec4dbcda97002f2d8a094ebfa0d`。

## A #2628

第24回の本体参照観測器を同じ基線に再適用して、公開固定550入力の ordinary CHECK と先行の `may_specialize` を照合した。550本（受理421・拒否129）のうち、先行の構文走査が特殊経路ありと報告した入力は0本。この標本で先行走査の除外後に残る `all->specialized` の取消しを観測しなかった。

`may_specialize` と `source_loop` は同じ3つの形選択器を呼ぶ。先行走査は各定義のsourceの構文木を、loop・貸出し・match・capture等の局所条件を持たない状態で走査する。実際の評価では同じsource上の形に、これらの追加除外条件を適用する。特殊経路の退役を決めるには、代替する普通の経路での元の到達例と、呼出し時に選ばれるbodyの全候補を照合し、局所の現在状態と退出の証拠を比較する。 [先行走査と取消し](https://github.com/wakairo/NewLang_Compiler/blob/50d290adcf5f10e3f7ff2edcc987322e85f63063/src/semantic_check.c#L23533-L23654) · [第24回の普通経路の比較](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8182441816)

## B #2611

公開 `h1` の原本は基線で通常CHECK成功、`UNENTERED-ARM` は出ない。`j == 0` のBreakだけを `j == 1` に変更すると、初回の `j / a` へ到達し、`USIZE-DIVISION-NONZERO` で終了3になった。原本に `h1(0)` と `h1(5)` がそれぞれ1を返す検査を加えた版は、strict C17を出力し、GCC14・Clang23のO0・O2で4/4実行成功。到達の違いは実入力で区別できた。第24回に開いた、受理した試行の線形証明と診断へ渡る依存の違いは残る。 [先行の試行別記録](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8182814009)

## 新規の要約測定の基線

[Mの事前固定 b4482131](https://github.com/wakairo/NewLang_Evidence/tree/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2) の正例10本・対照2本をSHA-256照合後に測定した。通常CHECKは正例6本受理・4本拒否で、受理6本のうち5本は本体非参照の試行で全定義が完結し、1本は本体を要した。拒否対照、Deferred対照はともに終了3。正例の分母は10本。観測器は第24回の固定patchを基線に再適用し、12本の通常終了値がstock CLIと一致した。 [観測器のpatchと手順](https://github.com/wakairo/NewLang_Evidence/tree/21a5384f0f6f77146ab573cf5ac21be743325583/cycle24/track-p/measurement)

## A・Bの追加観測

`ab-baseline-observer.patch.gz` は基線への観測差分だけを含む。GCC 14.2 Release frontend-onlyで組み立て、`a/identity.tsv` に通常・観測CLIのSHA-256を記録した。Aは `tests/p1123/sources` の15本と公開の [S30原本](https://github.com/wakairo/NewLang_Evidence/blob/8465a196cd44264298e57418f4b9f7125ac7482b/good/S30.pank) を `--check`、引数なしのC17入口、`--audit-summaries` の3通りで実行した。48/48件で通常・観測の終了値と先頭コードが一致。先行走査24件で形を認識し、特殊経路に入った観測98回、通常の要約判定を始めてからの特殊経路突入と取消しは各0回。実CALLが読むのは登録済みの実bodyか、要約から合成されたloopを含まないbody。3選択器で実行時に追加される条件は除外だけである。通常判定の取消しを要する到達例は得られず、変更せずに防御の判定を維持する。特殊経路そのものの退役は、普通経路へ移した際の全対応範囲と証拠の照合を別に必要とする。 [通常の要約と取消し](https://github.com/wakairo/NewLang_Compiler/blob/50d290adcf5f10e3f7ff2edcc987322e85f63063/src/semantic_check.c#L23533-L23654) · [合成body](https://github.com/wakairo/NewLang_Compiler/blob/50d290adcf5f10e3f7ff2edcc987322e85f63063/src/told_call_internal.h#L51-L95)

Bは `b/original.pank`、`b/reachable.pank`、`b/native.pank`、`b/guarded.pank` を通常CHECK/C17で照合した。観測行を除いた8件の判定・出力はstock CLIと完全一致。元 `h1` の最初の経路では線形の矛盾があり通知callbackが呼ばれるが、矛盾を帰属できる条件は検出されない。続く実際の除算前提の3照会はすべて `fits=1`、`contradicts=0`、`unentered=0`。採用される根拠は「検査不要となる到達不能」という通知の条件を満たさない。条件をずらし初回を到達可能にした対照は通常CHECK/C17ともに `USIZE-DIVISION-NONZERO` で拒否し、通常の除数ガードを置いた対照は注意なしで通る。元例の最初の捨てた試行のcallbackから注意を追加する案は採らない。到達しない演算を通知する機能を作るなら、閉じた実ループの到達事実と通常の算術証明の出所を分けて扱う。 [線形の通知条件](https://github.com/wakairo/NewLang_Compiler/blob/50d290adcf5f10e3f7ff2edcc987322e85f63063/src/integer_guard.c#L4778-L4839)

Track Bが補足した通り、`original.pank` と `guarded.pank` は `main` を持たず、C17では定義を検査した後に入口の `P3-UNKNOWN-CALLEE` で止まる。定義の受理は通常CHECKで確認した。追加の `guarded-native.pank` では、除数0と7を実際に呼ぶ `main` を付けたまま通常CHECK、C17、GCC14・Clang23 ASan＋UBSanのO0/O2全4実行に成功した。 [Bの独立照合](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8188337570)
