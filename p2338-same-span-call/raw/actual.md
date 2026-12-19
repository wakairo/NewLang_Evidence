## P REPAIR ACTUAL · #2342 同じ span の後続呼出し

[C CHANGES REQUIRED](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7863323911) を個別 GET しました。保護 main `a1b7c55afcd6232f9d630ee051df6be8d72d2c08`、CURRENT_SPEC → Pank Minus 0.7、Draft #2342 の HEAD `56d89e2699a485b4d5df25ca605cd8812b9dbfde`、tree `4dc6bb108d21538c057304d8a61d29462935453c`、唯一の親 `f034eaf762ee56c250a5e8f5418f52d9e2e75c4c` を固定しました。

P 自作の複数要素 span と不変の添字で、同じ span の `len` による書込み・スキップ・連続呼出しを公開 HEAD で測ります。Copy した extent の割当失敗は既存 fault harness で分類、rollback、出力保全を確認します。前版の [PUBLIC HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7863263466) と [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/20a4e7687a48b5f84d64e2ecb921eb3dc87cbe1b/p2338-other-span-proof) を引き継ぎます。独立 R の原本と oracle は R の管理下です。
