fn calc127(x: u8, y: u8) -> u8 { if (u8(0) == y) { return u8(0);
 } else { unit };
 x / y }
fn calc149(x: u8, y: u8) -> u8 { if (y != u8(0)) { x % y } else { u8(0) } }
fn calc35(x: u32, y: u32) -> u32 { if (y != u32(0)) { x % y } else { u32(0) } }
fn calc98(x: u16, y: u16) -> u16 { if (u16(0) < y) { x / y } else { u16(0) } }
fn calc94(x: u16, y: u16) -> u16 { if (y == u16(0)) { return u16(0);
 } else { unit };
 x % y }
fn calc46(x: usize, y: usize) -> usize { calc45(x, y) }
fn calc22(x: u32, y: u32) -> u32 { if (u32(0) >= y) { return u32(0);
 } else { unit };
 x / y }
fn calc87(x: u8, y: u8) -> u8 { if (y == u8(0)) { u8(0) } else { x % y } }
fn calc11(x: usize, y: usize) -> usize { if (y == usize(0)) { usize(0) } else { x / y } }
fn main() -> unit { let n71 = if (coin()) { u64(0) } else { if (coin()) { u64(9) } else { u64(18446744073709551615) } };
 let n72 = if (coin()) { u64(0) } else { if (coin()) { u64(1) } else { u64(4) } };
 let v73 = calc70(n71, n72);
 let n160 = if (coin()) { usize(18446744073709551615) } else { if (coin()) { usize(9) } else { usize(0) } };
 let n161 = if (coin()) { usize(1) } else { if (coin()) { usize(0) } else { usize(4) } };
 let v162 = calc159(n160, n161);
 let n12 = if (coin()) { usize(18446744073709551615) } else { if (coin()) { usize(9) } else { usize(0) } };
 let n13 = if (coin()) { usize(1) } else { if (coin()) { usize(0) } else { usize(4) } };
 let v14 = calc11(n12, n13);
 let n76 = if (coin()) { u64(9) } else { if (coin()) { u64(0) } else { u64(18446744073709551615) } };
 let n77 = if (coin()) { u64(4) } else { if (coin()) { u64(0) } else { u64(1) } };
 let v78 = calc75(n76, n77);
 let n81 = if (coin()) { u32(4294967295) } else { if (coin()) { u32(0) } else { u32(9) } };
 let n82 = if (coin()) { u32(0) } else { if (coin()) { u32(4) } else { u32(1) } };
 let v83 = calc80(n81, n82);
 let n84 = if (coin()) { u32(4294967295) } else { if (coin()) { u32(0) } else { u32(9) } };
 let n85 = if (coin()) { u32(1) } else { if (coin()) { u32(0) } else { u32(4) } };
 let v86 = calc80(n84, n85);
 let n54 = if (coin()) { usize(9) } else { if (coin()) { usize(0) } else { usize(18446744073709551615) } };
 let n55 = if (coin()) { usize(0) } else { if (coin()) { usize(1) } else { usize(4) } };
 let v56 = calc53(n54, n55);
 let n57 = if (coin()) { usize(18446744073709551615) } else { if (coin()) { usize(9) } else { usize(0) } };
 let n58 = if (coin()) { usize(1) } else { if (coin()) { usize(0) } else { usize(4) } };
 let v59 = calc53(n57, n58);
 let n109 = if (coin()) { usize(0) } else { if (coin()) { usize(18446744073709551615) } else { usize(9) } };
 let n110 = if (coin()) { usize(1) } else { if (coin()) { usize(0) } else { usize(4) } };
 let v111 = calc60(n109, n110);
 let n112 = if (coin()) { usize(0) } else { if (coin()) { usize(18446744073709551615) } else { usize(9) } };
 let n113 = if (coin()) { usize(1) } else { if (coin()) { usize(0) } else { usize(4) } };
 let v114 = calc60(n112, n113);
 let n115 = if (coin()) { usize(18446744073709551615) } else { if (coin()) { usize(9) } else { usize(0) } };
 let n116 = if (coin()) { usize(1) } else { if (coin()) { usize(4) } else { usize(0) } };
 let v117 = calc60(n115, n116);
 let n47 = if (coin()) { usize(0) } else { if (coin()) { usize(18446744073709551615) } else { usize(9) } };
 let n48 = if (coin()) { usize(4) } else { if (coin()) { usize(0) } else { usize(1) } };
 let v49 = calc46(n47, n48);
 let n50 = if (coin()) { usize(0) } else { if (coin()) { usize(18446744073709551615) } else { usize(9) } };
 let n51 = if (coin()) { usize(0) } else { if (coin()) { usize(1) } else { usize(4) } };
 let v52 = calc46(n50, n51);
 let n150 = if (coin()) { u8(0) } else { if (coin()) { u8(9) } else { u8(255) } };
 let n151 = if (coin()) { u8(1) } else { if (coin()) { u8(4) } else { u8(0) } };
 let v152 = calc149(n150, n151);
 let n153 = if (coin()) { u8(9) } else { if (coin()) { u8(0) } else { u8(255) } };
 let n154 = if (coin()) { u8(1) } else { if (coin()) { u8(4) } else { u8(0) } };
 let v155 = calc149(n153, n154);
 let n156 = if (coin()) { u8(0) } else { if (coin()) { u8(9) } else { u8(255) } };
 let n157 = if (coin()) { u8(0) } else { if (coin()) { u8(1) } else { u8(4) } };
 let v158 = calc149(n156, n157);
 let n99 = if (coin()) { u16(9) } else { if (coin()) { u16(65535) } else { u16(0) } };
 let n100 = if (coin()) { u16(4) } else { if (coin()) { u16(0) } else { u16(1) } };
 let v101 = calc98(n99, n100);
 let n102 = if (coin()) { u16(65535) } else { if (coin()) { u16(9) } else { u16(0) } };
 let n103 = if (coin()) { u16(4) } else { if (coin()) { u16(1) } else { u16(0) } };
 let v104 = calc98(n102, n103);
 let n164 = if (coin()) { u8(9) } else { if (coin()) { u8(0) } else { u8(255) } };
 let n165 = if (coin()) { u8(0) } else { if (coin()) { u8(1) } else { u8(4) } };
 let v166 = calc163(n164, n165);
 let n95 = if (coin()) { u16(65535) } else { if (coin()) { u16(0) } else { u16(9) } };
 let n96 = if (coin()) { u16(1) } else { if (coin()) { u16(0) } else { u16(4) } };
 let v97 = calc94(n95, n96);
 let n2 = if (coin()) { u16(0) } else { if (coin()) { u16(65535) } else { u16(9) } };
 let n3 = if (coin()) { u16(0) } else { if (coin()) { u16(4) } else { u16(1) } };
 let v4 = calc1(n2, n3);
 let n5 = if (coin()) { u16(65535) } else { if (coin()) { u16(0) } else { u16(9) } };
 let n6 = if (coin()) { u16(1) } else { if (coin()) { u16(4) } else { u16(0) } };
 let v7 = calc1(n5, n6);
 let n8 = if (coin()) { u16(65535) } else { if (coin()) { u16(9) } else { u16(0) } };
 let n9 = if (coin()) { u16(4) } else { if (coin()) { u16(1) } else { u16(0) } };
 let v10 = calc1(n8, n9);
 let n67 = if (coin()) { u64(0) } else { if (coin()) { u64(18446744073709551615) } else { u64(9) } };
 let n68 = if (coin()) { u64(1) } else { if (coin()) { u64(0) } else { u64(4) } };
 let v69 = calc66(n67, n68);
 let n29 = if (coin()) { u8(255) } else { if (coin()) { u8(9) } else { u8(0) } };
 let n30 = if (coin()) { u8(0) } else { if (coin()) { u8(4) } else { u8(1) } };
 let v31 = calc28(n29, n30);
 let n32 = if (coin()) { u8(255) } else { if (coin()) { u8(9) } else { u8(0) } };
 let n33 = if (coin()) { u8(1) } else { if (coin()) { u8(4) } else { u8(0) } };
 let v34 = calc28(n32, n33);
 let n36 = if (coin()) { u32(0) } else { if (coin()) { u32(4294967295) } else { u32(9) } };
 let n37 = if (coin()) { u32(4) } else { if (coin()) { u32(0) } else { u32(1) } };
 let v38 = calc35(n36, n37);
 let n39 = if (coin()) { u32(0) } else { if (coin()) { u32(4294967295) } else { u32(9) } };
 let n40 = if (coin()) { u32(0) } else { if (coin()) { u32(1) } else { u32(4) } };
 let v41 = calc35(n39, n40);
 let n42 = if (coin()) { u32(0) } else { if (coin()) { u32(9) } else { u32(4294967295) } };
 let n43 = if (coin()) { u32(1) } else { if (coin()) { u32(4) } else { u32(0) } };
 let v44 = calc35(n42, n43);
 let n61 = if (coin()) { usize(9) } else { if (coin()) { usize(18446744073709551615) } else { usize(0) } };
 let n62 = if (coin()) { usize(4) } else { if (coin()) { usize(0) } else { usize(1) } };
 let v63 = calc60(n61, n62);
 let n146 = if (coin()) { u16(0) } else { if (coin()) { u16(9) } else { u16(65535) } };
 let n147 = if (coin()) { u16(0) } else { if (coin()) { u16(4) } else { u16(1) } };
 let v148 = calc145(n146, n147);
 let n106 = if (coin()) { u16(0) } else { if (coin()) { u16(9) } else { u16(65535) } };
 let n107 = if (coin()) { u16(4) } else { if (coin()) { u16(0) } else { u16(1) } };
 let v108 = calc105(n106, n107);
 let n16 = if (coin()) { usize(9) } else { if (coin()) { usize(18446744073709551615) } else { usize(0) } };
 let n17 = if (coin()) { usize(1) } else { if (coin()) { usize(0) } else { usize(4) } };
 let v18 = calc15(n16, n17);
 let n19 = if (coin()) { usize(0) } else { if (coin()) { usize(18446744073709551615) } else { usize(9) } };
 let n20 = if (coin()) { usize(1) } else { if (coin()) { usize(0) } else { usize(4) } };
 let v21 = calc15(n19, n20);
 let n23 = if (coin()) { u32(0) } else { if (coin()) { u32(4294967295) } else { u32(9) } };
 let n24 = if (coin()) { u32(1) } else { if (coin()) { u32(4) } else { u32(0) } };
 let v25 = calc22(n23, n24);
 let n139 = if (coin()) { u64(0) } else { if (coin()) { u64(18446744073709551615) } else { u64(9) } };
 let n140 = if (coin()) { u64(4) } else { if (coin()) { u64(0) } else { u64(1) } };
 let v141 = calc138(n139, n140);
 let n142 = if (coin()) { u64(18446744073709551615) } else { if (coin()) { u64(0) } else { u64(9) } };
 let n143 = if (coin()) { u64(0) } else { if (coin()) { u64(1) } else { u64(4) } };
 let v144 = calc138(n142, n143);
 let n118 = if (coin()) { usize(0) } else { if (coin()) { usize(9) } else { usize(18446744073709551615) } };
 let n119 = if (coin()) { usize(0) } else { if (coin()) { usize(1) } else { usize(4) } };
 let v120 = calc60(n118, n119);
 let n121 = if (coin()) { usize(9) } else { if (coin()) { usize(0) } else { usize(18446744073709551615) } };
 let n122 = if (coin()) { usize(0) } else { if (coin()) { usize(4) } else { usize(1) } };
 let v123 = calc60(n121, n122);
 let n124 = if (coin()) { usize(0) } else { if (coin()) { usize(18446744073709551615) } else { usize(9) } };
 let n125 = if (coin()) { usize(4) } else { if (coin()) { usize(1) } else { usize(0) } };
 let v126 = calc60(n124, n125);
 let n129 = if (coin()) { u8(0) } else { if (coin()) { u8(9) } else { u8(255) } };
 let n130 = if (coin()) { u8(1) } else { if (coin()) { u8(4) } else { u8(0) } };
 let v131 = calc128(n129, n130);
 let n132 = if (coin()) { u8(0) } else { if (coin()) { u8(255) } else { u8(9) } };
 let n133 = if (coin()) { u8(4) } else { if (coin()) { u8(0) } else { u8(1) } };
 let v134 = calc128(n132, n133);
 let n135 = if (coin()) { u8(0) } else { if (coin()) { u8(255) } else { u8(9) } };
 let n136 = if (coin()) { u8(1) } else { if (coin()) { u8(4) } else { u8(0) } };
 let v137 = calc128(n135, n136);
 let n88 = if (coin()) { u8(0) } else { if (coin()) { u8(9) } else { u8(255) } };
 let n89 = if (coin()) { u8(1) } else { if (coin()) { u8(4) } else { u8(0) } };
 let v90 = calc87(n88, n89);
 let n91 = if (coin()) { u8(0) } else { if (coin()) { u8(255) } else { u8(9) } };
 let n92 = if (coin()) { u8(0) } else { if (coin()) { u8(1) } else { u8(4) } };
 let v93 = calc87(n91, n92);
 unit }
fn calc28(x: u8, y: u8) -> u8 { calc27(x, y) }
fn calc159(x: usize, y: usize) -> usize { if (usize(0) == y) { return usize(0);
 } else { unit };
 x / y }
fn calc75(x: u64, y: u64) -> u64 { calc74(x, y) }
fn calc128(x: u8, y: u8) -> u8 { calc127(x, y) }
fn calc105(x: u16, y: u16) -> u16 { if (u16(0) >= y) { return u16(0);
 } else { unit };
 x % y }
fn calc27(x: u8, y: u8) -> u8 { let ok26 = y != u8(0);
 if (ok26) { x % y } else { u8(0) } }
fn calc15(x: usize, y: usize) -> usize { if (y != usize(0)) { x / y } else { usize(0) } }
fn calc45(x: usize, y: usize) -> usize { if (usize(0) < y) { x % y } else { usize(0) } }
fn calc53(x: usize, y: usize) -> usize { if (y == usize(0)) { return usize(0);
 } else { unit };
 x / y }
fn calc1(x: u16, y: u16) -> u16 { if (u16(0) < y) { x % y } else { u16(0) } }
fn calc145(x: u16, y: u16) -> u16 { if (y == u16(0)) { return u16(0);
 } else { unit };
 x / y }
fn calc163(x: u8, y: u8) -> u8 { if (u8(0) < y) { x / y } else { u8(0) } }
fn coin() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g;
   deallocate(allocation, raw);
   true }, } }
fn calc65(x: u64, y: u64) -> u64 { let ok64 = y != u64(0);
 if (ok64) { x / y } else { u64(0) } }
fn calc138(x: u64, y: u64) -> u64 { if (u64(0) < y) { x / y } else { u64(0) } }
fn calc70(x: u64, y: u64) -> u64 { if (y != u64(0)) { x / y } else { u64(0) } }
fn calc74(x: u64, y: u64) -> u64 { if (u64(0) == y) { return u64(0);
 } else { unit };
 x / y }
fn calc79(x: u32, y: u32) -> u32 { if (u32(0) != y) { x % y } else { u32(0) } }
fn calc60(x: usize, y: usize) -> usize { if (y != usize(0)) { x % y } else { usize(0) } }
fn calc80(x: u32, y: u32) -> u32 { calc79(x, y) }
fn calc66(x: u64, y: u64) -> u64 { calc65(x, y) }
