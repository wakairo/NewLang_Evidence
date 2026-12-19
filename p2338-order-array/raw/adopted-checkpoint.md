## P 採用基点照合と比較の私有 checkpoint · #2338

#2335 の採用を個別 GET。実 main `06551992b3b22aa69e22d0e0a208da1550b597a3`、tree `5752ad33e1f4ea35ca8b1c5c2301b2462f465ba5`、順序付き親 `01dda912dbed9869ec870ed6fe885ce087ad7642`、`2febca59c5c4c588a79d07090482d31785e772e2`。注釈 tag `spec-minus-0.7` を peel した先も同じ実 main。旧 pin との差は4文書で `src`、`include`、`tests`、CMake、workflow は一致。FIRST と旧候補 `12cbabf` を保全し、比較差分を同一内容で新基点に移した私有 HEAD は `9d28e501bbbb1632b3ef1f5dccd3c02b69cb5e67`。 [C 実基点確認](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7860521630) · [採用PR](https://github.com/wakairo/NewLang_Compiler/pull/2335)

比較した実値の Copy 元と到達辺を CHECK／C17 の共有照会で確かめ、狭い型上限の投影と unsigned の順序差に利用。u32／usize／u8／符号付き、拡幅、同一値 Copy・逆向き、明示 Return／Break と二つの Continue を含む正例10件は CHECK、標準出力と名前付き C17 の一致、strict GCC／Clang O0/O2 と実 assert が成功。別値、別上端、等号込み、偽辺、join、直接書換え／named call の書換え、別 Continue、signed 差の負例11件で拒否・標準出力0・出力保全を確認。既存 CTest は再検証中。

固定 Array の旧実装は4個の限定されたコンストラクタと固定 index に特化した発行・C17 経路を持ち、旧対照はそのまま保全。0.7 の通常値引数／戻り値と、実 loan の scoped span の実装候補を分けて確認します。
