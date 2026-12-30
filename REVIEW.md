# 第26回 独立Track F · 既知の直和のDomain終端

**採用可。** [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8206937914) · [固定版と審査範囲](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8206933911)

| 対象 | 完全SHA | tree |
|---|---|---|
| 基線 | `569d7452c85284e4d437b567eda9417f9938abb8` | `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e` |
| 候補 | `514662c1daf5ce309918a26ef9721a30b50a9631` | `283e168dc0f28d1de2c2c3af06086ea1327aab18` |

F専用のCloudターミナルで分離取得・再ビルド。Linux x86-64 Debian 13、GCC 14.2.0、CMake 3.31.10、Release frontend-only。変更は `src/semantic_check.c` と恒久試験2ファイル。基線と候補の規範は同一。初回入力固定 `7c667de7691c39b2b821a43464a2bbf62a3e1b34`、外側availability追加 `436c14ce25d5ca675f02ebc0ba623ceaa98d6584`、未選択署名追加 `38c16d82e2ca433894467c3ef3cb78d147c32c86`。

## 規則と実装

[Pank Minus 0.7＋errata](https://github.com/wakairo/NewLang_Compiler/tree/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference) の §§14.5–6、26.10–13。実Domainのfinalizeは生存rootと依存貸出しがないことを求める。通常の値渡しで移転する所有者入り直和では実variantのpayloadが選択腕に移る。全腕は型・消費・網羅性を検査する。

- 変更は検査中の腕が非実行と分かり、仮のpayloadにDomain IDが無い場合だけ、Domain表の終了処理を省く。引数は `LifetimeDomain` を要求する通常の値利用を通る。具体Domainがある場合や実行可能な腕では、Domainの生存検査とrootの検査を継続する。 [引数の型と値利用](https://github.com/wakairo/NewLang_Compiler/blob/514662c1daf5ce309918a26ef9721a30b50a9631/src/semantic_check.c#L4231) · [finalizeの条件](https://github.com/wakairo/NewLang_Compiler/blob/514662c1daf5ce309918a26ef9721a30b50a9631/src/semantic_check.c#L2724)
- [腕の検査](https://github.com/wakairo/NewLang_Compiler/blob/514662c1daf5ce309918a26ef9721a30b50a9631/src/semantic_check.c#L19736) は既知variantと異なる場合だけ非実行を記録する。C17ではDomainの発行・終了自体に独立の命令は無く、終端の引数評価とMATCHの実行順は既存の生成規則で処理する。元のバイナリと生成Cの測定では、各variantが選択した一つの腕の値・確保・終了順を照合した。 [C17処理](https://github.com/wakairo/NewLang_Compiler/blob/514662c1daf5ce309918a26ef9721a30b50a9631/src/c17_copy_call_internal.h#L5366)

## 独立照合

| 入口 | 基線 | 候補 |
|---|---:|---:|
| CHECK・名前付きC17 | 2受理・30拒否 | 11受理・21拒否 |
| 厳格C17 GCC O0/O2 native | 8/8 | 34/34 |
| ASan＋UBSanによる候補native | 対象外 | 34/34 |
| 拒否時の既存inode・時刻・内容と未作成先の保全 | 30/30 | 21/21 |

- 公開原本 `e2`・`e3`・同型 `e_relay3` はバイト列を維持した。基線の最初の診断は両入口で `P3-DEAD-DOMAIN`。候補で両入口・実行が通った。独立対照では腕順、実Left／Right／Empty、既知直接呼出しの本体に置いたMATCHを確認した。 [原本固定木](https://github.com/wakairo/NewLang_Evidence/tree/670e20b610de4e2890e234fa75a28b5d4037e07c/advisor-probes/compiler-569d7452/controls)
- 独立の3variant対照は、選択腕に固有の戻り値31／43／63を検査し、通常 `A1:1 F1 A2:1 F2 A3:1 F3`。確保位置1、2、3の単独失敗をそれぞれ注入し、該当箇所だけ `N` が出て解放が無く、他の確保は通常どおり一回ずつ解放された。実rootを終了してからDomainを渡す対照も、実値97と `A1:1 F1`／`N1:1` を確認した。
- 生きた実rootは `P3-GOVERNED-ROOTS-LIVE`、依存loanは `P3-REF-CONFLICT`、実行腕の二重消費は `P3-USE-AFTER-CONSUME`。非実行腕でも同じ二重消費の診断に到達し、型違い `P3-TYPE-MISMATCH`、終了漏れ `P5-SCOPE-OBLIGATION`、wildcard `P6-PAYLOAD-DISCARD`、欠落／重複 `P6-EXHAUSTIVENESS` が残る。旧Holdingの元Domain・元Allocationと非選択署名の先頭診断も一致。
- 一部の腕だけが別の外側Domainを消費する対照は、候補で `P6-AVAILABILITY-JOIN`。事前には受理を予測した対照で、基線は手前で `P3-DEAD-DOMAIN`。Copy直和でも同じ外側availabilityの不一致を与えると両版 `P6-AVAILABILITY-JOIN` であった。全腕で外側Domainの責務を揃えた対照は候補で受理された。既存の外側合流制約を残す。
- 2個のDomain payload variantを持つ直和を直接関数の仮引数にする一般形は、両版とも `P8-SIGNATURE-PRECISION`。通常関数内の既知MATCHと区別した。所有者入り直和の一般化はこの判定の範囲外。

`p2468/run.py`、`p2557/holding.py`、`p2557/owner_continue.py` を両版で実行し合格。Clang、LLVM、全CTest、リモートCIは実行していない。Compilerの両worktreeはdetachedで差分なし。
