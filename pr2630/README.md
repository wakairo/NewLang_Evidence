# 第23回 Track F #2630 旧候補の独立審査記録

**判定は保留。** 対象 `5eca7408beddb948214dd2619b5d8fd08700aa7b`、tree `f83570124fca32356dac983be313c82430c2b003`。直前の候補は `56bbd418724dc7d40636aac87a86bb4fe2e93918`、tree `f717033ed1e2bf746b0bc2a06ac400ab76ff886f`。先行候補を別に独立審査してから着手した。#2557の保留と修正版のRE-RELEASEを受け、このSHAの実測と静的所見を保全する。 [先行審査](https://github.com/wakairo/NewLang_Compiler/issues/2628#issuecomment-8176949499) · [最初のRELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8176683710) · [保留](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8176810584) · [修正版](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8177003603)

## 採用を保留する根拠

旧候補で再構成した積を返すBreakでは `moved_domain_product` が立ち、元の実Domainと外側の枠を各Breakで確認する。それに続く `copy_frame && !moved_domain_product` の条件で、通常の `join_copy_changes` から外れる。そこにある `nl_raw_join` は通常のメモリ内容の合流を行う。 `exit_domain_product` は各辺のCopyメンバーと同一Domainを受け取って旧wrapperを終えるための処理で、rawの出口状態の合流を補わない。今回の実測は外側にすでに置いた値を使う読取りと保持を確認した。再構成した積を返すBreakの手前でraw内容が変わる場合の、後続の観測は実測していない。この静的所見からこのSHAの採用可は出さない。 [通常の合流](https://github.com/wakairo/NewLang_Compiler/blob/5eca7408beddb948214dd2619b5d8fd08700aa7b/src/semantic_check.c#L12784-L12818) · [Breakで外れる条件](https://github.com/wakairo/NewLang_Compiler/blob/5eca7408beddb948214dd2619b5d8fd08700aa7b/src/semantic_check.c#L16954-L16967) · [積を受け取る側](https://github.com/wakairo/NewLang_Compiler/blob/5eca7408beddb948214dd2619b5d8fd08700aa7b/src/semantic_check.c#L16440-L16477)

## 固定対照の結果

基準は §§27.5–7、27.9、34.9。最初の18本と、観測後に別に固定した4本を通常CHECKとC17に流した。親版は既存の外側配置例だけ受理。旧候補は **9受理、13拒否**。正例はGCC 14.2 strict C17のO0/O2で実行22回、同じ条件でASan＋UBSanの実行22回を照合した。全拒否例は既存C出力の内容、inodeとmtimeおよび不在の出力先を保全した。 [最初の固定](https://github.com/wakairo/NewLang_Evidence/tree/8b423f74c5c77d46d75c73893f24eb64310473a4/pr2630) · [追加の固定](https://github.com/wakairo/NewLang_Evidence/tree/f947faa1843aca9aa31a7ee7561c82d15a2e43a8/pr2630)

| 対照 | 結果 |
| --- | --- |
| Cの公開原本、外側配置の対照 | 親の原本は `P14-LOOP-CARRY`。旧候補の原本は通常両入口と実行で成功、0→1→2→3。外側配置版は両版で値3 |
| 独立2 Continue、分岐した2 Break、BreakとReturn | 0周／複数周の値13／41／86／86。二つのBreakの値39／83、ReturnとBreakの値67／90。全正例は同じ実Domainを正しい処理へ渡す |
| 実配置・貸出し | 最初に確保したu8の実値61を、元のDomainで反復中と退出後に読む。成功 `A1 F1`、初回確保失敗 `N1`、別置の外側read loanも維持。配置を残してDomainを終える対照は `P3-GOVERNED-ROOTS-LIVE` |
| Copy欄の再検査 | ガード付きの同じ2辺は13／SIZE_MAX。ガード無しと、初回は来ない側に二周目で入る加算は `USIZE-ADDITION-PRECISION`。coverageで正例・負例ともスカラーのfresh化を確認 |
| 旧wrapper、非Copyの責務、旧placeの借用 | 旧wrapper再使用・元のDomainの二重消費は `P3-USE-AFTER-CONSUME`。Breakの未処理は `P5-SCOPE-OBLIGATION`。外側ownerの条件付き消費は `P6-AVAILABILITY-JOIN`。旧wrapper fieldのlive refは `P3-REF-CONFLICT` |
| 対象の境界 | 2 loop引数のM原本、2 Domainを再構成、Continueの新Domainは `P14-LOOP-CARRY`。別Domainへ違えるBreakと外側スカラーを書き換えるContinueは `P14-LOOP-PRECISION` |

## 実装の照合

- 同じ型だけでは足りない。新wrapperと旧wrapperが違う時、旧値は終了済み、新値はfreshでloose、各メンバーに元の正しいaggregate ownerがあり、唯一のDomainメンバーと実Domainのliveなvalue IDが一致する。外側のDomain・region・place・scopeと未処理packageに対する通常のframe検査を使う。 [同一視の条件](https://github.com/wakairo/NewLang_Compiler/blob/5eca7408beddb948214dd2619b5d8fd08700aa7b/src/control.c#L1097-L1157) · [外側frame](https://github.com/wakairo/NewLang_Compiler/blob/5eca7408beddb948214dd2619b5d8fd08700aa7b/src/semantic_check.c#L12593-L12607)
- すべての到達Continueを調べ、元のDomainは残しながらスカラーのvalue IDと値域を新しくして本体を再検査する。後退辺はheaderへのraw・packageの包含を必要とする。ループ後の新しい積はメンバーの所有を移してから旧wrapperを終える。証跡には未改変ソースの経路観測と通常バイナリとの出力SHA照合を含む。 [再検査](https://github.com/wakairo/NewLang_Compiler/blob/5eca7408beddb948214dd2619b5d8fd08700aa7b/src/semantic_check.c#L16277-L16375) · [header](https://github.com/wakairo/NewLang_Compiler/blob/5eca7408beddb948214dd2619b5d8fd08700aa7b/src/control.c#L1357-L1394)
- #2628の `may_specialize`、`collect_summaries`、`decide_by_summaries` と `source_loop` 冒頭の特殊経路選択を親版と比較し、ソースが一致した。固定20本は親と同じ判定、正例40実行一致。普通のloopは要約を保存し、特殊形は見送る。Aの真の取消し辺の一般到達性は未確認。公開G07・V07・S30の合否と実確保解放14/14・18/18・3/3、B19の行496拒否と出力保全も確認した。Clang、全CTest、公開大規模集合は今回再実行していない。修正版の計測とは混ぜていない。

## 再現

`observations/identity.txt` の両コミットをGCC 14.2.0、CMake 3.31.10、Release frontend-only、既定要約構成でビルドする。 `observations/run-controls.py COMPILER inputs OUTDIR observations/trace.c` と `additional` 版を実行する。 `INPUTS.sha256` は `inputs`、`ADDITIONAL.sha256` は `additional` から照合。実測は `observations/*pr*.json` と `owner-san.json`。rawの標準出力・診断、通常生成Cは `observations/raw.tar.gz`。経路測定は兄弟ディレクトリ `pr2629` の `instrument.py` と `observations/probe-owner.py` を用いる。フィールドに実値61を保持するケースは外側の配置・権限の対照であり、Breakで変更したraw内容の合流対照には数えない。
