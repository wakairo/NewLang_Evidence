# 第29回 Track F #2649 の独立審査

**指定範囲で採用可。** 二つの独立したowner入り直和を通常の直接関数に別々の実引数として渡し、各出口で両方の実責務を終了する候補。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8215869874)

| 版 | 完全SHA | tree |
| --- | --- | --- |
| 実main基線 | `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb` | `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2` |
| #2649固定HEAD | `cb54bc2e02079c27c7b7181a78669ef9b1dd9b04` | `fde760d7d71591ac353a386f694ff3231fcb562c` |

候補の直接親は `3e76ecd05e6f632744cb8d31a0c2a920b922bc22`。指定mainは祖先。Pank Minus 0.7とerrataの規範blobは同一。普通の移転と直接呼出し、各実元の終了は§§16.3.7、18.1a–b、26.26a、27を照合した。 [版と直接親](identity.tsv) · [仕様blob](specification.tsv)

- 公開 `m1` と `p4` は、実main両入口の `P8-SIGNATURE-PRECISION` から候補両入口0になった。 `m1` は成功二つ・第一のみ失敗・第二のみ失敗・両失敗。 `p4` は明示Vacantと、別に確保される実owner。各実確保を元の領域で一度だけ解放した。
- 独立の同名義ownerには実値17/93を使い、位置の異なるCopy引数と全空の合成を確認。別名義・別サイズでは `Cabinet` と `Crate` に逆のtag順で実値17/93を入れ、実行時ブール、Copy 211、早期Return／通常の末尾を照合した。割当成功で早期側は `A1:1 F1 A2:1 A3:2 F3 F2`、通常側はフラグの試行だけを失敗させ `N1:1 A2:1 A3:2 F2 F3`。両ownerの確保失敗の各組合せを含む8設定でC17の値・確保・終了順が一致した。
- 実引数の型違いは `P3-TYPE-MISMATCH`、同じ旧ownerを両formalに与えるか関数内で二度終える対照は `P3-USE-AFTER-CONSUME`。早期・通常の出口で片方を残す対照は `P5-SCOPE-OBLIGATION`。拒否15例すべてで既存の名前付き出力の値・inode・mtimeと未作成出力先を保全した。公開9例のうち `m1` 以外の8例は先頭診断が変わらなかった。
- 実装は定義側で各formalのvariantの組合せを独立したworldで検査してからcaseを公開し、実callでは各formalのactualから `CustodyExit` を取り、出口ごとに全元の責務を照合する。複数owner入力のscalar/unit終端を対象にし、m4の別名義直和への結果移転などは今回の採用範囲外。

実装と別のF Cloud、GCC 14.2／CMake 3.31.10、Release frontend-only。19固定例は基線19拒否、候補4受理・15拒否で両入口一致。厳格C17 O0/O2の通常とASan＋UBSanは候補各36/36。両版の同梱holdingは終了0。LLVM、全CTest、未指定のowner複合形、非公開R試料は審査範囲外。 [固定試料](groups/inputs) · [結果表](results/matrix.tsv) · [原ログ](results/raw-logs.tar.gz) · [再現手順](REPLAY.md)
