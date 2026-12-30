# 第29回 Track F #2650 最終HEADの独立審査

**#2650 最終HEADは指定範囲で採用可。** 先行 #2649 の採用可を記録で確認し、先行対照と二つの追加修復を最終版で再検査した。 [最終RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8216120811) · [先行#2649のF判定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8216061702)

| 版 | SHA | tree |
| --- | --- | --- |
| 指定実main | `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb` | `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2` |
| #2649 | `cb54bc2e02079c27c7b7181a78669ef9b1dd9b04` | `fde760d7d71591ac353a386f694ff3231fcb562c` |
| #2650 最終 | `17039ebb6c7d59b8919886713a9f2e3962786353` | `4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c` |

指定基線・先行候補は最終版の祖先。直前HEAD `1e2d5d35e4f4f513f8567e3b05dd96e053397a4f` からの追加は普通のCopy積結果とその固定試験、台帳、文書。実測はRELEASE指定の最終版、先行#2649、指定基線の3版。Pank Minus 0.7規範とerrataは同じ。 [固定版と親](identity.tsv) · [規範blob](specification.tsv)

- **#2649の再確認。** 公開 `m1` と `p4`、異なる二ownerとCopy引数は先行と最終版で受理。旧元の二重使用、型違い、早期・通常の出口にownerを残す負例でも、先行の最初の診断と出力保全を維持した。既存公開9本のうち `h06`／`h17` だけが先行比で新たに受理された。
- **通常の `Closed` Copy積。** 公開原本は基線・先行の両入口 `P8-SIGNATURE-PRECISION` から最終版の両入口0へ変わった。別名義・別サイズ1/2バイトの独立ownerに値17/93、Copy引数211を渡す対照では、早期側がCopy積を93/17の順、通常tailが17/93の順で返す。空のfieldは0。実確保／OOM8設定で元の実領域と終了順が一致。早期Return・通常tailのいずれでも元ownerが残る対照3本は `P5-SCOPE-OBLIGATION`。 [Cの公開Copy積例](https://github.com/wakairo/NewLang_Evidence/blob/d840e66a4e5b9f256e387f26b43e4cfabb969549/cycle29/c/ledger/public-extensions/m1-copy-result.nl)
- **単一ループのMATCHからの退出。** 公開 `h06`／`h17` は基線・先行の両入口 `CUSTODY-MATCH-CONTINUATION` から最終版で両入口0。全成功・第1／第2／第3確保失敗を個別に注入し、失敗した位置でReturnまたはBreakし、その前の成功だけが解放。独立対照で実payloadの値が周回に一致し、所有腕を終了してから直接Return／Breakする形も確認した。ownerを残すContinue、Return、Break対照4本は `P5-SCOPE-OBLIGATION`。
- 実装は投影前のplace範囲を退出状態に保持し、消えたrootを実退出に対応させる。projected rootでもsum、Domain、Allocation、backingの終了条件を外さない。C17が非borrowedの所有MATCHからループをたどる条件は認証済みの退出射影。生成したCでも `h06` の関数Returnと `h17` のループBreakの差を照合した。 [生成C](results/generated-c17.tar.gz)

別F CloudでGCC 14.2／CMake 3.31.10、Release frontend-only。固定32例は通常CHECKと名前付きC17で基線32拒否、先行4受理・28拒否、最終12受理・20拒否。厳格C17 O0/O2の通常とASan＋UBSanは最終各104/104、3版のholdingは終了0。拒否時は既存出力のバイト列・inode・mtimeと未作成出力先を保全した。LLVM、全CTest、他の未達、非公開R原本は審査範囲外。 [行別結果](results/matrix.tsv) · [原ログ](results/raw-logs.tar.gz) · [再現手順](REPLAY.md)
