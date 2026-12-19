## P FIRST · 編集前 · #2350 修復を先行

基点 main `2b76722` と #2348 `b962671` で同じ P 自作11入力を無変更のまま実測。spec §13.8 の貸出終了後は、実正常辺の依存を保持した同じ結果だけを渡す。§26.1 の型・tag・payload と各正常辺を照合し、§27.3 の状態合流を維持する。独立 R の原本は読んでいない。

| P 対照 | main → #2348 | 期待と最初の不足 |
|---|---|---|
| loan 外 `outside` (`6e53056b…`) | CHECK 0／C17 0 → 0／0、strict GCC O0/O2 native 合格 | 実 payload 173、End 83 |
| loan 内 `inside` (`40a59143…`) と直接 scrutinee (`3843f973…`) | CHECK 3／C17 3 → 3／3、`RESULT-MATCH-PROFILE` | 同じ173と83。最初は `function_match` の貸出内資格。 |
| `decoder` (`70f0370f…`) と前置走査 `scan-helper` (`7e30aa26…`) | decoder は両 pin とも同じ match 診断。走査は `USIZE-ADDITION-PRECISION` → `RESULT-MATCH-PROFILE` | 正常は (2,173,1) と (4,61,1)。短入力 (4,0,0)、終端 (2,0,2)。貸出の外で実結果を照合する。 |
| 負対照 | mode は `P3-WRITE-REF-REQUIRED`、脱出は `P8-EXIT-DEPENDENCY`、他4件は match 入口で先に拒否 | 拒否はすべて標準出力ゼロ、名前付き出力の bytes／inode／mtime／ctime と未作成先を保全。 |

現段階の仮説は、Array の read loan で、貸出に依存しない実 Copy sum package の検査を既存の exhaustive match と共有すること。loan の post-state と scope 終了、C17 の実辺・実値は修復候補で別途検証する。ソース11原本と期待、両 pin の raw／SHA を保全しました。production は未編集。C の優先指示に従い #2350 の source-fragment 修復を先行します。 [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2349#issuecomment-7866663314) · [#2350 CHANGES REQUIRED](https://github.com/wakairo/NewLang_Compiler/issues/2344#issuecomment-7866676691)
