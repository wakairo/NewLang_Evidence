# 第23回 Track F #2630 修正版の独立審査

**Fの確認範囲では採用可。** 実基線 `7386181f97cbb252187685ee1fa3cb4c44f7aae8`、tree `f717033ed1e2bf746b0bc2a06ac400ab76ff886f`。候補 `0c37dfa921fb46b129a5527a30c63719168f0b2b`、tree `e195562450c03191ed10649228ffbf0c73ebf5d6`、直親 `5eca7408beddb948214dd2619b5d8fd08700aa7b`。実基線を再ビルドし、先行の #2629 の固定バイナリとバイト単位で一致。Linux x86-64、GCC 14.2.0、CMake 3.31.10、Release frontend-only・既定要約入口。 [C RE-RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8177003603) · [旧候補のF報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8177111476)

## Break後のraw内容

旧候補との差は、ソースでは `copy_frame && !moved_domain_product` から `copy_frame` に戻した条件。各Breakで同じ実Domainと外側のframeを検査した後、全正常Breakの `join_copy_changes` から `nl_raw_join` へ進み、その後で `exit_domain_product` が積を受け取る。Returnは関数の退出辺を使い、Continueのheaderに対するraw包含も維持された。未改変ソースのcoverageで、公開対照と独立対照がBreak照合、raw合流、積の移転に達することを確認し、通常版と終了状態・生成CのSHAを照合した。 [合流関数](https://github.com/wakairo/NewLang_Compiler/blob/0c37dfa921fb46b129a5527a30c63719168f0b2b/src/semantic_check.c#L12784-L12818) · [Breakの合流と後続処理](https://github.com/wakairo/NewLang_Compiler/blob/0c37dfa921fb46b129a5527a30c63719168f0b2b/src/semantic_check.c#L16954-L17007)

| 事前固定した対照 | 修正版のCHECK/C17と実行 |
| --- | --- |
| P公開原本そのまま | 受理。Breakで書いたbyteを退出後に7と読む |
| 二つのBreakで共通のoffsetへ書く | 受理。分岐ごとのbyte1=53／149と共通のbyte2=97、既存のbyte0=101を確認 |
| 片方のBreakだけbyte1を初期化 | `P4-UNSPECIFIED-READ`、退出後のbyte1読取りを両入口で拒否。既存Cと不在の出力先を保持 |
| ContinueとBreakで別々のbyteを更新 | 受理。退出後にContinueの37とBreakの91 |
| ReturnとBreakを分ける | 受理。Returnは49と実責務の終了。Breakだけが退出後のbyte3=72を読む。確保失敗は8 |

実基線はこの5本を `P14-LOOP-CARRY`、旧候補は5本を `P4-UNSPECIFIED-READ` で拒否した。修正版は正例4本を受理し、部分初期化の拒否は維持。正例のGCC strict C17 O0/O2の各条件で、元の実値、確保成功・失敗・解放を計20実行照合。同じ条件のASan＋UBSanも20実行成功。 [固定入力と期待](https://github.com/wakairo/NewLang_Evidence/tree/83a06f45037a0189a30b47d975464178782f3e82/pr2630-revised)

## 実Domain、二周目、回帰

- Cの組み直し原本はCHECK・C17・実行まで成功して値3。継続する元のDomain／実配置からの読取り61、初回確保失敗時の後始末、二つの到達Continue、同じDomainを運ぶ二つのBreak、Returnと通常退出を維持。独立・比較22本は旧候補と同じ9受理・13拒否。正例の厳格GCC C17実行22回、同ASan＋UBSan実行22回が値と資源列に一致。
- 二周目にだけ到達する片側の加算は `USIZE-ADDITION-PRECISION`。ガード付きの対照は13とSIZE_MAX。旧wrapper／Domainの再使用、実配置を残したDomain終了、未処理のBreak、liveな旧field参照を目的診断で拒否。別Domain、複数owner、2 loop引数、外側のplaceを書き換えるContinueは受理範囲を広げない。全負例で名前付き出力保全を照合。
- #2628固定20本は11受理・9拒否、正例40実行。 `may_specialize`、`collect_summaries`、`decide_by_summaries`、`source_loop` の特殊経路選択は実基線と同じ。 `all->specialized` が通常の要約試行の取消しを駆動する対照は引き続き未観測。
- 公開R40全40本とS30は #2629 の合否・先頭エラーと一致。G07は確保・解放14/14、V07は標準4,096で18/18、S30は3/3、B19は行496 `FIELD-STALE-BASE` と出力保全。公開R40の正例20本とS30は自己検査を通過。候補の恒久試験3正例・5負例も成功。
- Clang・全CTest・公開の大規模集合は独立再測定をしていない。恒久試験のCが報告したコンパイラ自身の3,659箇所の故障注入は参照に留め、独立実行の分母にはしない。実行で注入したのは各生成プログラムの確保失敗。

## 復元と再実行

`observations/identity.txt` は正確なSHA・treeとRelease binaryのSHA-256、 `INPUTS.sha256` は `inputs` から照合する。公開原本はPの公開archiveと候補の恒久試験の両方にSHAが一致する。 `observations/run-controls.py COMPILER INPUTS OUTDIR TRACE_C` は正負と出力、C17実行を記録する。ownerの `INPUTS` は兄弟の `pr2630/inputs` と `pr2630/additional`、特殊ループは #2628の固定版。同じ生成Cに `native-sanitizers.py OUTDIR INPUTS/oracle.json TRACE_C RESULT_JSON` を適用する。 `probe-revised.py` は兄弟の `pr2629/instrument.py` のcoverageバイナリを使う。公開集合は同じ `pr2629/public-run.py`。観測値・診断・生成C・資源列は `observations` の行別JSONと `raw.tar.gz` に収録した。
