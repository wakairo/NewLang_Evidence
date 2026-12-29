# Domainを運ぶ直和の終端関数

Mの無変更原本 `sealed_carry.pank`（SHA-256 `c605460073d7827d8307e39082da79644ea3e86299a866512697b96f8436d349`）をP1固定 `be91af3887145abbb8812c8962ead4fdf05cb8e3` で観測した。 `finish_permit(t: Permit) -> unit` が3:1–8:2で `P8-SIGNATURE-PRECISION`、ループ前。関数定義を残してmainをunitだけにした対照も同じ拒否。字句内の `Permit` 消費matchと、`LifetimeDomain` を直接受けて終了するhelperはCHECKとC17を通過した。後者にgoverned live rootの残るDomainを渡すとCHECKとC17とも `P3-GOVERNED-ROOTS-LIVE` で拒否し、named出力を保全した。拒否例のrawに含まれるnamed出力はsentinel。

`body_signature_type` では `LifetimeDomain` payloadはplainではなく、既存affine relayは同型を返す経路、P1の `custody_terminal_signature` はptr・Allocation・Domainを持つ積のpayloadが対象。署名受付の後にも `registered_call` の `nl_sum_authority(expected)` に基づく `P3-AUTHORITY-SUMMARY-UNSUPPORTED` があり、新しい契約と実引数を照合する入口が必要になる。P1の単一腕C17検査も、独立定義で立証した同じformal・variantの実本体に限って適用する。

最小の検討単位は、Domainを唯一の非空payloadとする具体的な直和を一個値で受け取る既知の非再帰direct関数のwhole consuming match。§14.5–6、§18.1a、§26.1に従い、独立定義ではvariantごとに責務を検査する。実callでは親sumと実payloadの所属、元Domainとavailability、終了を妨げる live root／依存するlive capabilityの不在を確かめ、既存の `finalize_domain` を実際に適用する。全正常／Return辺で元Domainの消費と終了を確認する。payloadless variantはsum全体を消費する。Domainの終端はBackingの発行・EndRoot・解放を付加しない。未知variant、未証明の依存、非選択署名で成立するまで精度拒否を維持する。実装・追加ビルドは行っていない。
