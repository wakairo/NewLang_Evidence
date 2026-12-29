# 第23回 同じDomainを返す `break` の raw 内容

修正版 `d44b12dc478a2da18b26a1feef0896c7d3ff7700`、tree `5a70eb0e8f7b766156bc9dc3620122052b460ed2`。直前の候補 `9cc52509475185167dea8986523363d4924ee494` は、同じDomainを運ぶ積を返す正常出口で `join_copy_changes` を省いていた。この出口で外側のPlaceの更新がなくても、既存のraw backingの内容は書込みによって変わり得る。修正版は同じ `join_copy_changes` を通し、通常の `nl_raw_join` で実際の全Break辺に共通する内容だけを保持してから、積の移転を確定する。Placeと同一Domain、旧積の終了、退出責務の照合は維持する。 [審査対象 #2630](https://github.com/wakairo/NewLang_Compiler/pull/2630)

`owner-break-raw-write.nl` は、正常に確保したStorageへBreakする腕でバイト7を書き、ループ退出後に読んで値を確認する。直前の候補は通常CHECK/C17とも `P4-UNSPECIFIED-READ`。修正版は両入口受理し、GCC 14.2とClang 23.1.3の厳格C17 O0/O2・両ASan+UBSanの6走行で成功した。恒久試験 `p2557_owner_continue.integration` に入力を追加した。既存raw unit 10件、raw storage cycle、p2576正負、所有と近傍の試験を含む局所CTest 19件がすべて成功した。LLVM Debug全件は今回の局所検証に含まれない。

Continueはheader形成時のraw共通合流と各後退辺のraw包含を維持する。Returnは関数の退出targetと `end_bindings`、`end_operands`、スコープ投影に従って別の出口記録に入り、今回のBreakの積移転を通らない。通常の非所有Breakも従来のframeと合流を使う。

公開基点 `ec0fd296e54facaf55a935917cab30123d6b3306` から私有bundleで親候補と修正版を復元し、tree、親、全blob IDを用いた差分SHA-256を照合した。復元の記録とバイナリ・bundleのSHA-256を収録した。
