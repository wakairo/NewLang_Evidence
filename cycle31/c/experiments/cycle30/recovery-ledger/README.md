# 第30回 区間台帳の比較試験

[公表結果](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8226197840) の再現資料。元の課題は [配布キット](delivery/pank-v30-recovery-ledger-kit.tar.gz)、WSLの実行手順は [WSL-24.04.md](delivery/WSL-24.04.md)。オーナーが返した[記録](records/pank-v30-recovery-ledger-final.tar.gz)には114要求の応答・各公開判定・費用がある。封印試験は実験終了後に公開し、[事前ハッシュ](kit/HOLDOUT.sha256)に一致する。下の再現に課金や認証は要らない。

比較用のC第60版とPank第52版は [選定と最終結果](evaluation/comparison.json) のSHAに固定した。両言語とも厳格C17とASan・UBSanの各構成で372シナリオ・39,515観測が一致し、ソースレビューで21/21。一致件数とレビューの根拠は [採点基準](kit/ASSURANCE.md) に従う。

固定版 `e165edcdaee105632f821ff88d74baec78dddc5b` の Pank frontend と GCC 14 を用意し、このディレクトリで実行する。コンパイラのビルド手順は上記WSL文書にある。

```bash
sha256sum -c SHA256SUMS
replay_root="$(mktemp -d)"
python3 kit/grade.py c evaluation/base.c "$replay_root/c" --stage 3 --sealed kit/holdout.json
python3 kit/grade.py pank evaluation/base.nl "$replay_root/pank" --stage 3 --sealed kit/holdout.json --compiler "$PANK_RECOVERY_COMPILER"
```
