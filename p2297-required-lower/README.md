# Track P #2297 初期値より弱いループ下限

Pank Minus 0.8 §§27.5–27.9、27.11、34.9。保護 main は `c6ff814902310d1c22f786c1105f7122059e8738`。Draft #2298 の元 HEAD は `2a4562adba5202e74493d1de816d978e0b387471`、tree は `3450de033a3a8ab2dc6b3db2aca801d833860ed2`。今回の HEAD、tree、親、差分 SHA は `final-tree-pin.txt`、公開照合と自然 CI は `public-pin.json`、`public-ci.json`。[C の修正指示](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7767937427) · [Bool Break の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7768606348)

## 初回と修正後

C の原例は `cases/weaker-than-entry.pank`（274 B、SHA-256 `24abd1410f85d857ed84b7fbccd47c038fa4d1b2f5a37e458d9f70bb7cec5466`）。旧 HEAD は CHECK 3、C17 発行要求 3、`P14-CONTINUE-RANGE`。保護 main は 3、3、`USIZE-SUBTRACTION-PRECISION`。初回は native 未到達。初期値 3 の旧 HEAD 対照と明示 assert 対照は発行成功。各ソース、実行コマンド、stdout/stderr/status、既存出力と未作成先の観測を `comparisons/` に保存した。[P FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7768836092)

CHECK は、実際の Copy 由来で選ぶ一つの usize carry について、各減算の右辺の上限から必要な下限を集める。実初期値から得る下限、到達する Continue の実値で得る弱い候補、減算で必要な下限を最大三候補として試す。採用候補はそれ自身で到達を判定し、同一 loop の全到達 Continue と初期値で再検証する。C17 は同じ owned evidence を再検証し、各減算に必要な分を、その演算の字句上の範囲に合わせて使う。

| 対照 | 最終結果 |
| --- | --- |
| 初期値 8、到達 Continue 3、減算に下限 2 が必要 | CHECK、owned、C17、strict C17 O0/O2 と native 成功。保持した下限は 3。結果 1、減算 2 回。 |
| 同じ Copy を二番目の slot から読む | 同じ結果 1、減算 2 回。 |
| 下限要求 2 と 4、演算の順を逆にする、右辺をガード付きの別 carry にする | 両順とも成立、必要な下限を集約。字句上の上限が異なる用例も発行できる。 |
| 強い下限で到達しない辺、到達辺の再検査でさらに弱くなる例 | 強い下限 8 を保つ例、3 に弱めて閉じる例、2 に弱めて閉じる例を owned で確認。 |
| 初期値不足、到達する Continue が 1、弱めた結果に新しく到達する不正辺、別の由来 | 静的拒否。標準出力 0 B、既存ファイルと未作成先を保全。 |
| bool Break | CHECK と owned は成功。C17 発行は 4、`V1-BACKEND-UNSUPPORTED`、標準出力 0 B、既存ファイルと未作成先を保全。Continue 1 の負例は CHECK 3。 |
| 複数の独立 slot、unit 混在、固定幅の範囲外対照 | 既存の正例と CHECK 境界を再確認。 |

`qualify-normal.sh`、`qualify-native.sh`、`qualify-san.sh` に実行方法と版固定を記録した。GCC/Clang の native 対照は正例 23、拒否・出力保全 17、fragment 4。このほか `fragment-probe/` に公開 fragment API の 8 件、`supplementary/` に native usize 上限と三つの carry の対照を収録した。候補の OOM 検査は、登録 344、実 CHECK 293、名前付き出力 704 の failure point と回復を確認した。`final-ctest-audit.txt` が全 CTest、`address-ctest.log` と `undefined-ctest.log` が各 15 件の対象検証を記録する。LLVM を含む hosted matrix は自然 CI に引き渡した。

[初版の固定 Evidence](https://github.com/wakairo/NewLang_Evidence/tree/587e4608156dd4ca721ed0c6dad2fa5c9501f6fa/p2297) · [slot 修復の固定 Evidence](https://github.com/wakairo/NewLang_Evidence/tree/a3427ae0a1b758486ac4f9a950c1beec08f718e3/p2297-slot-repair)
