# #2630 修正版の固定対照

C RE-RELEASE の基点 `7386181f97cbb252187685ee1fa3cb4c44f7aae8`、候補 `0c37dfa921fb46b129a5527a30c63719168f0b2b`、tree `e195562450c03191ed10649228ffbf0c73ebf5d6`。元のowner関連22本を同じ入力で再実行する。 `inputs/raw/published-break-write.nl` はP公開原本とSHA-256を照合し、他の4本は §24 と §§27.5–7・27.9 から独立に固定した。 [C RE-RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8177003603) · [P公開原本](https://github.com/wakairo/NewLang_Evidence/tree/8a626630d88b887a6805ba2722a5a1b5e757cef2/cycle23/p-conformance/owner-raw-break)

両Breakで書いた同じoffsetは初期化済みとして保持し、具体値は実際に通った側の値とする。片側しか書いていないoffsetは、先の書込みが無ければ未指定のまま。Continue側のraw変更とBreak側の変更を確認し、Returnの独立出口の責務とBreak後に到達する読取りを分ける。元のDomain・field packages・元のAllocationを使い、全成功と注入した取得失敗について資源列を判定する。CHECKと名前付きC17の既存・不在出力、GCCの厳格C17 O0/O2、可能な正例のASan/UBSanを照合する。
