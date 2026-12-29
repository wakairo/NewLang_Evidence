struct Glade { larch: Option<ptr<Glade>>, delta: u8 }
fn stage231() -> unit { let n9 = if (coin()) { true } else { false };
 let d1 = lifetime_domain();
 match try_allocate_one<Glade>() { None => { finalize_domain(d1);
   unit }, Some(g19) => { let OneBacking { allocation, raw } = g19;
   let al4 = allocation;
   let sl21 = into_slot<Glade>(raw);
   let p2 = loan_read(d1) { |s20| initialize(sl21, Glade { delta: u8(94), larch: Option<ptr<Glade>>::None }, s20) };
   match try_allocate_one<Glade>() { None => { let e23 = loan_exclusive_read(d1) { |z24| destroy(p2, z24) };
     deallocate(al4, erase_slot<Glade>(e23));
     finalize_domain(d1);
     unit }, Some(g22) => { let OneBacking { allocation, raw } = g22;
     let al5 = allocation;
     let sl26 = into_slot<Glade>(raw);
     let p3 = loan_read(d1) { |s25| initialize(sl26, Glade { delta: u8(21), larch: Option<ptr<Glade>>::None }, s25) };
     loan_read(d1) { |s10| link6(p2, p3, n9, s10) };
     let v11 = loan_read(d1) { |s12| look8(p2, s12) };
     let e13 = loan_exclusive_read(d1) { |z14| destroy(p3, z14) };
     deallocate(al5, erase_slot<Glade>(e13));
     let v15 = loan_read(d1) { |s16| look8(p2, s16) };
     let e17 = loan_exclusive_read(d1) { |z18| destroy(p2, z18) };
     deallocate(al4, erase_slot<Glade>(e17));
     finalize_domain(d1);
     unit }, } }, };
 unit }
fn calc64(x: u64) -> u64 { if (x <= u64(1844674407370955161)) { x * u64(10) } else { u64(0) } }
fn calc161(x: u8) -> u8 { if (u8(25) >= x) { x * u8(10) } else { u8(0) } }
fn stage235() -> unit { let n87 = if (coin()) { usize(595056260442243601) } else { if (coin()) { usize(595056260442243600) } else { usize(0) } };
 let v88 = calc86(n87);
 let n202 = if (coin()) { u32(1431655766) } else { if (coin()) { u32(1431655765) } else { u32(0) } };
 let v203 = calc201(n202);
 let n141 = if (coin()) { usize(595056260442243601) } else { if (coin()) { usize(595056260442243600) } else { usize(0) } };
 let v142 = calc86(n141);
 unit }
fn stage216() -> unit { let n187 = if (coin()) { u64(6148914691236517206) } else { if (coin()) { u64(6148914691236517205) } else { u64(0) } };
 let v188 = calc186(n187);
 let n189 = if (coin()) { u64(6148914691236517205) } else { if (coin()) { u64(0) } else { u64(6148914691236517206) } };
 let v190 = calc186(n189);
 let n191 = if (coin()) { u64(6148914691236517206) } else { if (coin()) { u64(0) } else { u64(6148914691236517205) } };
 let v192 = calc186(n191);
 let n183 = if (coin()) { usize(9223372036854775807) } else { if (coin()) { usize(0) } else { usize(9223372036854775808) } };
 let v184 = calc182(n183);
 unit }
fn calc158(x: usize) -> usize { if (x > usize(1844674407370955161)) { return usize(0);
 } else { unit };
 x * usize(10) }
fn calc205(x: u8) -> u8 { let ok204 = x <= u8(8);
 if (ok204) { x * u8(31) } else { u8(0) } }
fn stage227() -> unit { let n52 = if (coin()) { u32(138547332) } else { if (coin()) { u32(138547333) } else { u32(0) } };
 let v53 = calc51(n52);
 let n54 = if (coin()) { u32(138547332) } else { if (coin()) { u32(138547333) } else { u32(0) } };
 let v55 = calc51(n54);
 let n99 = if (coin()) { u16(2115) } else { if (coin()) { u16(2114) } else { u16(0) } };
 let v100 = calc98(n99);
 unit }
fn calc97(x: u16) -> u16 { let ok96 = x <= u16(2114);
 if (ok96) { x * u16(31) } else { u16(0) } }
fn cut7(x: ptr<Glade>, s: ref<read,LifetimeDomain>) -> unit { let w = ref_from_ptr(write, x, s);
 store(w@larch, Option<ptr<Glade>>::None) }
fn calc127(x: u64) -> u64 { calc126(x) }
fn calc114(x: u64) -> u64 { if (u64(595056260442243600) >= x) { x * u64(31) } else { u64(0) } }
fn stage220() -> unit { let n118 = if (coin()) { u8(9) } else { if (coin()) { u8(8) } else { u8(0) } };
 let v119 = calc117(n118);
 let n120 = if (coin()) { u8(0) } else { if (coin()) { u8(9) } else { u8(8) } };
 let v121 = calc117(n120);
 let n122 = if (coin()) { u8(0) } else { if (coin()) { u8(8) } else { u8(9) } };
 let v123 = calc117(n122);
 let n115 = if (coin()) { u64(0) } else { if (coin()) { u64(595056260442243601) } else { u64(595056260442243600) } };
 let v116 = calc114(n115);
 unit }
fn calc126(x: u64) -> u64 { if (u64(1844674407370955161) >= x) { x * u64(10) } else { u64(0) } }
fn calc71(x: u8) -> u8 { if (x > u8(127)) { return u8(0);
 } else { unit };
 x * u8(2) }
fn stage223() -> unit { let n90 = if (coin()) { u16(32768) } else { if (coin()) { u16(32767) } else { u16(0) } };
 let v91 = calc89(n90);
 let n92 = if (coin()) { u16(32767) } else { if (coin()) { u16(0) } else { u16(32768) } };
 let v93 = calc89(n92);
 let n94 = if (coin()) { u16(32767) } else { if (coin()) { u16(0) } else { u16(32768) } };
 let v95 = calc89(n94);
 let n171 = if (coin()) { usize(1844674407370955161) } else { if (coin()) { usize(0) } else { usize(1844674407370955162) } };
 let v172 = calc158(n171);
 unit }
fn calc185(x: u64) -> u64 { if (x > u64(6148914691236517205)) { return u64(0);
 } else { unit };
 x * u64(3) }
fn stage230() -> unit { let n80 = if (coin()) { u64(0) } else { if (coin()) { u64(1844674407370955162) } else { u64(1844674407370955161) } };
 let v81 = calc57(n80);
 let n82 = if (coin()) { u64(1844674407370955161) } else { if (coin()) { u64(1844674407370955162) } else { u64(0) } };
 let v83 = calc57(n82);
 let n84 = if (coin()) { u64(1844674407370955161) } else { if (coin()) { u64(1844674407370955162) } else { u64(0) } };
 let v85 = calc57(n84);
 unit }
fn calc108(x: u16) -> u16 { if (x > u16(2114)) { return u16(0);
 } else { unit };
 x * u16(31) }
fn stage215() -> unit { let n78 = if (coin()) { u32(2147483648) } else { if (coin()) { u32(2147483647) } else { u32(0) } };
 let v79 = calc77(n78);
 let n210 = if (coin()) { u8(86) } else { if (coin()) { u8(0) } else { u8(85) } };
 let v211 = calc136(n210);
 let n212 = if (coin()) { u8(86) } else { if (coin()) { u8(0) } else { u8(85) } };
 let v213 = calc136(n212);
 let n112 = if (coin()) { usize(1844674407370955161) } else { if (coin()) { usize(1844674407370955162) } else { usize(0) } };
 let v113 = calc111(n112);
 unit }
fn calc130(x: usize) -> usize { if (x <= usize(9223372036854775807)) { x * usize(2) } else { usize(0) } }
fn calc98(x: u16) -> u16 { calc97(x) }
fn calc27(x: u64) -> u64 { if (x <= u64(595056260442243600)) { x * u64(31) } else { u64(0) } }
fn stage232() -> unit { let n44 = if (coin()) { u8(8) } else { if (coin()) { u8(0) } else { u8(9) } };
 let v45 = calc43(n44);
 let n46 = if (coin()) { u8(0) } else { if (coin()) { u8(9) } else { u8(8) } };
 let v47 = calc43(n46);
 let n48 = if (coin()) { u8(0) } else { if (coin()) { u8(8) } else { u8(9) } };
 let v49 = calc43(n48);
 unit }
fn calc77(x: u32) -> u32 { calc76(x) }
fn calc198(x: u16) -> u16 { let ok197 = x <= u16(6553);
 if (ok197) { x * u16(10) } else { u16(0) } }
fn look8(x: ptr<Glade>, s: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, x, s);
 match read(r@larch) { None => { u8(0) }, Some(t) => { let q = ref_from_ptr(read, t, s);
   read(q@delta) }, } }
fn calc86(x: usize) -> usize { if (x <= usize(595056260442243600)) { x * usize(31) } else { usize(0) } }
fn calc164(x: u64) -> u64 { if (x <= u64(9223372036854775807)) { x * u64(2) } else { u64(0) } }
fn stage217() -> unit { let n65 = if (coin()) { u64(1844674407370955161) } else { if (coin()) { u64(1844674407370955162) } else { u64(0) } };
 let v66 = calc64(n65);
 let n67 = if (coin()) { u64(0) } else { if (coin()) { u64(1844674407370955162) } else { u64(1844674407370955161) } };
 let v68 = calc64(n67);
 let n69 = if (coin()) { u64(0) } else { if (coin()) { u64(1844674407370955161) } else { u64(1844674407370955162) } };
 let v70 = calc64(n69);
 let n41 = if (coin()) { usize(6148914691236517205) } else { if (coin()) { usize(0) } else { usize(6148914691236517206) } };
 let v42 = calc40(n41);
 unit }
fn calc173(x: u64) -> u64 { if (x <= u64(6148914691236517205)) { x * u64(3) } else { u64(0) } }
fn calc51(x: u32) -> u32 { calc50(x) }
fn coin() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g;
   deallocate(allocation, raw);
   true }, } }
fn calc136(x: u8) -> u8 { if (x > u8(85)) { u8(0) } else { x * u8(3) } }
fn stage225() -> unit { let n137 = if (coin()) { u8(0) } else { if (coin()) { u8(86) } else { u8(85) } };
 let v138 = calc136(n137);
 let n139 = if (coin()) { u8(85) } else { if (coin()) { u8(86) } else { u8(0) } };
 let v140 = calc136(n139);
 unit }
fn calc40(x: usize) -> usize { let ok39 = x <= usize(6148914691236517205);
 if (ok39) { x * usize(3) } else { usize(0) } }
fn calc153(x: u16) -> u16 { calc152(x) }
fn calc131(x: usize) -> usize { calc130(x) }
fn calc101(x: u16) -> u16 { if (x > u16(6553)) { return u16(0);
 } else { unit };
 x * u16(10) }
fn stage221() -> unit { let n193 = if (coin()) { usize(1844674407370955161) } else { if (coin()) { usize(1844674407370955162) } else { usize(0) } };
 let v194 = calc158(n193);
 let n180 = if (coin()) { usize(6148914691236517205) } else { if (coin()) { usize(0) } else { usize(6148914691236517206) } };
 let v181 = calc179(n180);
 let n154 = if (coin()) { u16(21846) } else { if (coin()) { u16(0) } else { u16(21845) } };
 let v155 = calc153(n154);
 let n156 = if (coin()) { u16(0) } else { if (coin()) { u16(21845) } else { u16(21846) } };
 let v157 = calc153(n156);
 unit }
fn calc76(x: u32) -> u32 { if (x <= u32(2147483647)) { x * u32(2) } else { u32(0) } }
fn calc34(x: u8) -> u8 { if (x <= u8(25)) { x * u8(10) } else { u8(0) } }
fn calc179(x: usize) -> usize { let ok178 = x <= usize(6148914691236517205);
 if (ok178) { x * usize(3) } else { usize(0) } }
fn stage226() -> unit { let n165 = if (coin()) { u64(9223372036854775807) } else { if (coin()) { u64(9223372036854775808) } else { u64(0) } };
 let v166 = calc164(n165);
 let n167 = if (coin()) { u64(9223372036854775808) } else { if (coin()) { u64(0) } else { u64(9223372036854775807) } };
 let v168 = calc164(n167);
 let n169 = if (coin()) { u64(9223372036854775808) } else { if (coin()) { u64(0) } else { u64(9223372036854775807) } };
 let v170 = calc164(n169);
 unit }
fn calc201(x: u32) -> u32 { if (x > u32(1431655765)) { return u32(0);
 } else { unit };
 x * u32(3) }
fn calc152(x: u16) -> u16 { if (x <= u16(21845)) { x * u16(3) } else { u16(0) } }
fn stage224() -> unit { let n143 = if (coin()) { u16(0) } else { if (coin()) { u16(32767) } else { u16(32768) } };
 let v144 = calc89(n143);
 let n162 = if (coin()) { u8(26) } else { if (coin()) { u8(25) } else { u8(0) } };
 let v163 = calc161(n162);
 let n124 = if (coin()) { usize(595056260442243600) } else { if (coin()) { usize(595056260442243601) } else { usize(0) } };
 let v125 = calc86(n124);
 unit }
fn link6(x: ptr<Glade>, y: ptr<Glade>, c: bool, s: ref<read,LifetimeDomain>) -> unit { let w = ref_from_ptr(write, x, s);
 if (c) { store(w@larch, Option<ptr<Glade>>::Some(y)) } else { unit } }
fn stage234() -> unit { let n199 = if (coin()) { u16(0) } else { if (coin()) { u16(6553) } else { u16(6554) } };
 let v200 = calc198(n199);
 let n195 = if (coin()) { u8(26) } else { if (coin()) { u8(0) } else { u8(25) } };
 let v196 = calc34(n195);
 let n159 = if (coin()) { usize(1844674407370955162) } else { if (coin()) { usize(1844674407370955161) } else { usize(0) } };
 let v160 = calc158(n159);
 unit }
fn calc105(x: u16) -> u16 { calc104(x) }
fn calc111(x: usize) -> usize { if (x <= usize(1844674407370955161)) { x * usize(10) } else { usize(0) } }
fn stage222() -> unit { let n72 = if (coin()) { u8(128) } else { if (coin()) { u8(0) } else { u8(127) } };
 let v73 = calc71(n72);
 let n74 = if (coin()) { u8(0) } else { if (coin()) { u8(127) } else { u8(128) } };
 let v75 = calc71(n74);
 let n176 = if (coin()) { u8(0) } else { if (coin()) { u8(8) } else { u8(9) } };
 let v177 = calc117(n176);
 unit }
fn main() -> unit { stage214();
 stage215();
 stage216();
 stage217();
 stage218();
 stage219();
 stage220();
 stage221();
 stage222();
 stage223();
 stage224();
 stage225();
 stage226();
 stage227();
 stage228();
 stage229();
 stage230();
 stage231();
 stage232();
 stage233();
 stage234();
 stage235();
 unit }
fn stage219() -> unit { let n58 = if (coin()) { u64(0) } else { if (coin()) { u64(1844674407370955161) } else { u64(1844674407370955162) } };
 let v59 = calc57(n58);
 let n60 = if (coin()) { u64(1844674407370955161) } else { if (coin()) { u64(0) } else { u64(1844674407370955162) } };
 let v61 = calc57(n60);
 let n62 = if (coin()) { u64(0) } else { if (coin()) { u64(1844674407370955161) } else { u64(1844674407370955162) } };
 let v63 = calc57(n62);
 unit }
fn calc117(x: u8) -> u8 { if (x > u8(8)) { u8(0) } else { x * u8(31) } }
fn calc186(x: u64) -> u64 { calc185(x) }
fn stage228() -> unit { let n109 = if (coin()) { u16(2115) } else { if (coin()) { u16(2114) } else { u16(0) } };
 let v110 = calc108(n109);
 let n174 = if (coin()) { u64(0) } else { if (coin()) { u64(6148914691236517206) } else { u64(6148914691236517205) } };
 let v175 = calc173(n174);
 let n128 = if (coin()) { u64(1844674407370955162) } else { if (coin()) { u64(0) } else { u64(1844674407370955161) } };
 let v129 = calc127(n128);
 unit }
fn calc50(x: u32) -> u32 { if (x <= u32(138547332)) { x * u32(31) } else { u32(0) } }
fn calc145(x: u64) -> u64 { if (x > u64(1844674407370955161)) { u64(0) } else { x * u64(10) } }
fn calc89(x: u16) -> u16 { if (u16(32767) >= x) { x * u16(2) } else { u16(0) } }
fn calc43(x: u8) -> u8 { if (x <= u8(8)) { x * u8(31) } else { u8(0) } }
fn stage229() -> unit { let n28 = if (coin()) { u64(595056260442243601) } else { if (coin()) { u64(595056260442243600) } else { u64(0) } };
 let v29 = calc27(n28);
 let n30 = if (coin()) { u64(595056260442243601) } else { if (coin()) { u64(0) } else { u64(595056260442243600) } };
 let v31 = calc27(n30);
 let n32 = if (coin()) { u64(0) } else { if (coin()) { u64(595056260442243600) } else { u64(595056260442243601) } };
 let v33 = calc27(n32);
 let n102 = if (coin()) { u16(6553) } else { if (coin()) { u16(6554) } else { u16(0) } };
 let v103 = calc101(n102);
 unit }
fn calc182(x: usize) -> usize { if (x > usize(9223372036854775807)) { usize(0) } else { x * usize(2) } }
fn calc104(x: u16) -> u16 { if (x > u16(32767)) { return u16(0);
 } else { unit };
 x * u16(2) }
fn stage218() -> unit { let n35 = if (coin()) { u8(25) } else { if (coin()) { u8(26) } else { u8(0) } };
 let v36 = calc34(n35);
 let n37 = if (coin()) { u8(25) } else { if (coin()) { u8(26) } else { u8(0) } };
 let v38 = calc34(n37);
 let n106 = if (coin()) { u16(32768) } else { if (coin()) { u16(32767) } else { u16(0) } };
 let v107 = calc105(n106);
 unit }
fn stage214() -> unit { let n206 = if (coin()) { u8(0) } else { if (coin()) { u8(8) } else { u8(9) } };
 let v207 = calc205(n206);
 let n132 = if (coin()) { usize(9223372036854775808) } else { if (coin()) { usize(0) } else { usize(9223372036854775807) } };
 let v133 = calc131(n132);
 let n134 = if (coin()) { usize(9223372036854775807) } else { if (coin()) { usize(0) } else { usize(9223372036854775808) } };
 let v135 = calc131(n134);
 unit }
fn calc57(x: u64) -> u64 { calc56(x) }
fn calc56(x: u64) -> u64 { if (x > u64(1844674407370955161)) { return u64(0);
 } else { unit };
 x * u64(10) }
fn stage233() -> unit { let n146 = if (coin()) { u64(1844674407370955162) } else { if (coin()) { u64(1844674407370955161) } else { u64(0) } };
 let v147 = calc145(n146);
 let n148 = if (coin()) { u64(0) } else { if (coin()) { u64(1844674407370955161) } else { u64(1844674407370955162) } };
 let v149 = calc145(n148);
 let n150 = if (coin()) { u64(0) } else { if (coin()) { u64(1844674407370955161) } else { u64(1844674407370955162) } };
 let v151 = calc145(n150);
 let n208 = if (coin()) { usize(9223372036854775808) } else { if (coin()) { usize(0) } else { usize(9223372036854775807) } };
 let v209 = calc131(n208);
 unit }
