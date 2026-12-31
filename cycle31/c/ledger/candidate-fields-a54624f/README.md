# #2653 の候補と旧回帰

中間候補 `a54624f91e739a17f2e5b36ad2008c7c7ce16068`、tree `66ac3136c6a642d590a185a19c6bf624a67a0197`。親は #2652 の `79541b5cbd96fc00486ea168d9438142c9bd06c9`。条件と所有者の元・直接フィールドの長さとの対応を、呼出し時に条件が既知のときも保持する。Pの固定ビルドはSHA-256 `8e7d29f772e937c34717d508533f2e33c024fc17063804d4269deb49e2bf7db0`。 [実装の追試](https://github.com/wakairo/NewLang_Evidence/blob/377b001c28cb9b0be5d40a32f716e19cf4cfd2cb/TRACK_P_MEMO.md) · [#2653](https://github.com/wakairo/NewLang_Compiler/issues/2653)

Cは隔離原本とスクリプトの両方を凍結時のマニフェストで照合し、上記バイナリで再測定。旧29の正7系統（ptr 1、HeapArray 6）が通常CHECK、名前付きC17、厳格C17で成功し、通常と確保失敗の実行は計20/20成功。対照7系統は両入口とも拒否、既存出力7/7保全、新規出力7/7なし。旧28の正22本は全件成功。負5本とDeferred 3本は両入口で全件拒否し、既存出力の保全と新規出力なしを確認した。公開しているのは集計。 [旧29集計](old29-aggregate.json) · [旧28集計](old28-aggregate.json)

この結果は中間候補のもの。短絡右項で一時確保・解放を行う別の正例は、同じ中間候補でも `P13-JOIN-PRECISION` で拒否する。 [#2654](https://github.com/wakairo/NewLang_Compiler/issues/2654)
