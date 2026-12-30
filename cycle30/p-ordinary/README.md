# 第30回 Track P

オーナーの方針は #2136 のコメント 8218907326。Compiler実mainの基点は `e165edcdaee105632f821ff88d74baec78dddc5b`、treeは `4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c`。公開例の判定範囲はMの裁定に従った。 [オーナー方針](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8218907326) [Mの裁定](https://github.com/wakairo/NewLang_Evidence/blob/cd2b0f5b14bb2148e834e4ff17c5708e52e91d61/cycle30_m/VERDICT.md)

## 固定候補

- `d7eeb9d9ff01217fe4b3480f509dae5658b54f35`。末尾MATCHの形を要求せず、単一所有引数の委譲と通常Copy直和の結果を検査する。C17は入れ子の所有MATCHの各実Break・Continue・Returnで元の所有者の終了を確認する。投影済みの終了placeは、退出が当該placeを除いた記録がある場合に限り認める。
- `a138e84e370ce24eceada0b029e7325b43e520b4`。A2は両腕の責務と外側の継続を確認したうえで、評価済みBoolが選んだ辺の長さを使う。B4はHeapArrayの長さを既存の線形証明で合流結果の一部として扱い、同じ辺のBoolと対にする。CHECKとC17は同じ証明を使う。
- `6d2cc095a58e553cf76ab0ad4968c2a878b5c7a6`。#2270の検証済みreplayの存在は保持し、腕番号とbody IDの保存を削除。元の登録検証と退出収集条件は継続。 [独立Fの基線判断](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8219377623)
- `3d4d65f584ccf6b8ac544f544421ad39faf4fd3b`、tree `0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2`。a10/h09とm3/m4は、返すパッケージをAllocation・root世代・Domainで各実引数に結び付け、返さない各元を退出で閉じる。所有値を別の直和に移した後は、元の直和の履歴から解放しない。h07は正常MATCHの結果を保持し、関数結果を作る際に追加される早期Returnの非所有タグとCopy payloadを実退出ごとに照合する。
- h09の追加負例では、腕の片側だけが元を消費しない例を `P6-AVAILABILITY-JOIN`、合流を含まず返さない所有者を閉じず終了する例を `P5-SCOPE-OBLIGATION` で拒否した。所有引数なしの既存確保関数には元の分岐規則を適用し、Clang strictで見つけた未使用 `nl_release_one` を解消した。

## 再現

`inputs/` は公開原本とCが追加した対照。 `baseline.tsv` は最初の公開組に対する基点の終了コードと先頭診断データ。 `CHECK-C17.tsv` は両固定版の測定。記名出力は拒否時に番兵のまま、受理時は生成Cで置き換わることを確認した。 `NATIVE.tsv` はGCC/Clang strictおよびClang ASan/UBSanでの成功・各確保失敗の終了コードと確保解放列。従来のテストと共通の `tests/p2507/trace.c` で実行した。

Compiler作業ツリーの基点に、パッチを番号順に適用できる。公開PRの先行差分と同じ修正を確認するだけなら適用は不要。

```bash
gzip -dc part1.patch.gz | git am
gzip -dc part2.patch.gz | git am
gzip -dc part3.patch.gz | git am
```

固定Compilerでの手元検証は、通常の入口と追跡台帳を用いる。

```bash
newlangc --check inputs/B4_len_if_ok.nl
newlangc --emit-c17-to B4.c inputs/B4_len_if_ok.nl
python3 ci/minimum/corpus.py /path/to/newlangc
python3 tests/p2557/holding.py /path/to/newlangc clang-23 address,undefined
```

全追跡、固定整形、nativeの個票は同じディレクトリに保全。公開PRの独立採否と自然FullはTrack Cが記録する。

## 結果

公開34本を測定し、21本が両入口で受理、13本が両入口で拒否。B4の成功条件を反転・上書き・無関係な値に置換する例と、別owner・別呼出し結果・両辺true・短いsubspanの追加対照を拒否した。a07の無条件の `u8` 加算は、所有者の形制約を外した後に整数範囲が証明できない診断となった。

固定Releaseで追跡3,054件がすべて期待と一致。既存holding一式はGCC、Clang 23、Clang 23 ASan/UBSanで通過。公開17本のnativeを成功・失敗注入0〜6と3構成で357回実行し、確保されたIDが終了までにそれぞれ一度だけ解放されることを照合した。
