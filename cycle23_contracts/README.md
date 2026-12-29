# 第23回 Track M の対照

基線は NewLang_Compiler `ec0fd296e54facaf55a935917cab30123d6b3306`。
GCC 14.2.0 (Debian 14.2.0-19) の Release frontend build の `newlangc` SHA-256 は
`9ec5c0b9dd16fbf58eff741f6753e1a3788e551fee2ae83fec39dfa0fbf7f136`。

```sh
sha256sum -c SHA256SUMS
python3 replay.py /path/to/newlangc --cc gcc-14 --output /tmp/cycle23-m-replay
```

`report.json` は実行層ごとの exit code、`diagnostics.txt` は作業パスを除いた CHECK の診断、`audit/` は `--audit-summaries` の JSON 行。再実行の診断位置を比べる際は、作業パスの違いを除く。成功例は普通の C17 生成と GCC 14 の strict C17 O0/O2 で実行した。実値の照合は生成Cに残る source の assertion による。assume では assertion が省かれるため、実値の独立確認は check 版による。確保失敗を注入した試験、sanitizer、総合性能、本体の無い分割コンパイルは測っていない。

## 要約

- `ownership_contract.nl` は owner を値で渡し、帰る variant が片付けの責務を示す。通常の CHECK/C17/native は成功。10 call 中5件は結果に配列を持つため audit で unused。要約だけでの判定は観測していない。
- `exchange_contract.nl` は guard を添えた領域検査と、子の入替えを一段上の関数へ伝える。通常の CHECK/C17/native は成功。audit は `Exchange(t.data)` と別の `Change(t.touched)` を記録し、answered は0/6。
- `direct_fact.nl` は返った定数2を加算で使う。通常の CHECK/C17/native は成功。audit の1件は `origin` を `increment` から呼ぶ判断に要約を使用した。このCLIでも定義の source は利用可能。
- `conditional_result.nl` は `Some(hit)` と実 span の長さを結ぶ事実を要求し、CHECK 3 `SPAN-ELEMENT-BOUNDS`。 `written_guard.nl` は通常の `if`、`written_assert.nl` は真を作者が保証できる assertion を置く。両方 CHECK/C17/native 成功。
- `caller_fact_only.nl` は main が一つの適切な値を渡すが、callee に範囲条件が無い。§25.11 の本体検査で CHECK 3 `SPAN-ELEMENT-BOUNDS`。

## 版の適合と組合せ例

- `deposit_decl_only.nl`、`deposit_inline.nl`、`deposit_complete.nl` はいずれも型宣言の `SUM-PAYLOAD-PROFILE`。完全な対照は実 Empty と実 Held を区別して処理し、最初と2番目の確保失敗の出口を source に持つ。固定基線では本体へ到達しなかった。
- `rebuilt_owner.nl` と、同じ積の Copy 欄だけを更新する `forwarded_owner.nl` は `P14-LOOP-CARRY`。 `unchanged_owner.nl` と、外側の積を借りる `borrowed_owner.nl` は CHECK/C17/native 成功。後者は元の書き方とは別の対照。
- S30 の原本 `S30_original.pank` は公開 Evidence `8465a196cd44264298e57418f4b9f7125ac7482b:good/S30.pank` と同じ。CHECK 3 `USIZE-ADDITION-PRECISION`。 `S30_bind_only.nl` は加算を局所に束縛しただけで、同じ診断。 `S30_guard_only64.nl` は最大値で None にする一つの guard を追加した形、`S30_guard64.nl` はそれに局所束縛も足した形。どちらも x86-64 の CHECK/C17/native 成功。二つとも原本の合格には数えない。

[第23回の指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8175941829) · [固定仕様](https://github.com/wakairo/NewLang_Compiler/blob/ec0fd296e54facaf55a935917cab30123d6b3306/docs/reference/NewLang_v0_spec.md)
