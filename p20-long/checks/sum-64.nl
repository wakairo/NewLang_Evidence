sum Op { A0, A1(u32), A2, A3(u32), A4, A5(u32), A6, A7(u32), A8, A9(u32), A10, A11(u32), A12, A13(u32), A14, A15(u32), A16, A17(u32), A18, A19(u32), A20, A21(u32), A22, A23(u32), A24, A25(u32), A26, A27(u32), A28, A29(u32), A30, A31(u32), A32, A33(u32), A34, A35(u32), A36, A37(u32), A38, A39(u32), A40, A41(u32), A42, A43(u32), A44, A45(u32), A46, A47(u32), A48, A49(u32), A50, A51(u32), A52, A53(u32), A54, A55(u32), A56, A57(u32), A58, A59(u32), A60, A61(u32), A62, A63(u32) }
fn op(c: u32) -> Op {
if (c == u32(0)) { return Op::A0; } else { unit };
if (c == u32(1)) { return Op::A1(c); } else { unit };
if (c == u32(2)) { return Op::A2; } else { unit };
if (c == u32(3)) { return Op::A3(c); } else { unit };
if (c == u32(4)) { return Op::A4; } else { unit };
if (c == u32(5)) { return Op::A5(c); } else { unit };
if (c == u32(6)) { return Op::A6; } else { unit };
if (c == u32(7)) { return Op::A7(c); } else { unit };
if (c == u32(8)) { return Op::A8; } else { unit };
if (c == u32(9)) { return Op::A9(c); } else { unit };
if (c == u32(10)) { return Op::A10; } else { unit };
if (c == u32(11)) { return Op::A11(c); } else { unit };
if (c == u32(12)) { return Op::A12; } else { unit };
if (c == u32(13)) { return Op::A13(c); } else { unit };
if (c == u32(14)) { return Op::A14; } else { unit };
if (c == u32(15)) { return Op::A15(c); } else { unit };
if (c == u32(16)) { return Op::A16; } else { unit };
if (c == u32(17)) { return Op::A17(c); } else { unit };
if (c == u32(18)) { return Op::A18; } else { unit };
if (c == u32(19)) { return Op::A19(c); } else { unit };
if (c == u32(20)) { return Op::A20; } else { unit };
if (c == u32(21)) { return Op::A21(c); } else { unit };
if (c == u32(22)) { return Op::A22; } else { unit };
if (c == u32(23)) { return Op::A23(c); } else { unit };
if (c == u32(24)) { return Op::A24; } else { unit };
if (c == u32(25)) { return Op::A25(c); } else { unit };
if (c == u32(26)) { return Op::A26; } else { unit };
if (c == u32(27)) { return Op::A27(c); } else { unit };
if (c == u32(28)) { return Op::A28; } else { unit };
if (c == u32(29)) { return Op::A29(c); } else { unit };
if (c == u32(30)) { return Op::A30; } else { unit };
if (c == u32(31)) { return Op::A31(c); } else { unit };
if (c == u32(32)) { return Op::A32; } else { unit };
if (c == u32(33)) { return Op::A33(c); } else { unit };
if (c == u32(34)) { return Op::A34; } else { unit };
if (c == u32(35)) { return Op::A35(c); } else { unit };
if (c == u32(36)) { return Op::A36; } else { unit };
if (c == u32(37)) { return Op::A37(c); } else { unit };
if (c == u32(38)) { return Op::A38; } else { unit };
if (c == u32(39)) { return Op::A39(c); } else { unit };
if (c == u32(40)) { return Op::A40; } else { unit };
if (c == u32(41)) { return Op::A41(c); } else { unit };
if (c == u32(42)) { return Op::A42; } else { unit };
if (c == u32(43)) { return Op::A43(c); } else { unit };
if (c == u32(44)) { return Op::A44; } else { unit };
if (c == u32(45)) { return Op::A45(c); } else { unit };
if (c == u32(46)) { return Op::A46; } else { unit };
if (c == u32(47)) { return Op::A47(c); } else { unit };
if (c == u32(48)) { return Op::A48; } else { unit };
if (c == u32(49)) { return Op::A49(c); } else { unit };
if (c == u32(50)) { return Op::A50; } else { unit };
if (c == u32(51)) { return Op::A51(c); } else { unit };
if (c == u32(52)) { return Op::A52; } else { unit };
if (c == u32(53)) { return Op::A53(c); } else { unit };
if (c == u32(54)) { return Op::A54; } else { unit };
if (c == u32(55)) { return Op::A55(c); } else { unit };
if (c == u32(56)) { return Op::A56; } else { unit };
if (c == u32(57)) { return Op::A57(c); } else { unit };
if (c == u32(58)) { return Op::A58; } else { unit };
if (c == u32(59)) { return Op::A59(c); } else { unit };
if (c == u32(60)) { return Op::A60; } else { unit };
if (c == u32(61)) { return Op::A61(c); } else { unit };
if (c == u32(62)) { return Op::A62; } else { unit };
Op::A63(c)
}
fn go(o: Op, a: u32) -> u32 {
 match o {
 A0 => { if (a > u32(0)) { a } else { u32(0) } },
 A1(x) => { if (a > u32(1)) { x } else { u32(1) } },
 A2 => { if (a > u32(2)) { a } else { u32(2) } },
 A3(x) => { if (a > u32(3)) { x } else { u32(3) } },
 A4 => { if (a > u32(4)) { a } else { u32(4) } },
 A5(x) => { if (a > u32(5)) { x } else { u32(5) } },
 A6 => { if (a > u32(6)) { a } else { u32(6) } },
 A7(x) => { if (a > u32(7)) { x } else { u32(7) } },
 A8 => { if (a > u32(8)) { a } else { u32(8) } },
 A9(x) => { if (a > u32(9)) { x } else { u32(9) } },
 A10 => { if (a > u32(10)) { a } else { u32(10) } },
 A11(x) => { if (a > u32(11)) { x } else { u32(11) } },
 A12 => { if (a > u32(12)) { a } else { u32(12) } },
 A13(x) => { if (a > u32(13)) { x } else { u32(13) } },
 A14 => { if (a > u32(14)) { a } else { u32(14) } },
 A15(x) => { if (a > u32(15)) { x } else { u32(15) } },
 A16 => { if (a > u32(16)) { a } else { u32(16) } },
 A17(x) => { if (a > u32(17)) { x } else { u32(17) } },
 A18 => { if (a > u32(18)) { a } else { u32(18) } },
 A19(x) => { if (a > u32(19)) { x } else { u32(19) } },
 A20 => { if (a > u32(20)) { a } else { u32(20) } },
 A21(x) => { if (a > u32(21)) { x } else { u32(21) } },
 A22 => { if (a > u32(22)) { a } else { u32(22) } },
 A23(x) => { if (a > u32(23)) { x } else { u32(23) } },
 A24 => { if (a > u32(24)) { a } else { u32(24) } },
 A25(x) => { if (a > u32(25)) { x } else { u32(25) } },
 A26 => { if (a > u32(26)) { a } else { u32(26) } },
 A27(x) => { if (a > u32(27)) { x } else { u32(27) } },
 A28 => { if (a > u32(28)) { a } else { u32(28) } },
 A29(x) => { if (a > u32(29)) { x } else { u32(29) } },
 A30 => { if (a > u32(30)) { a } else { u32(30) } },
 A31(x) => { if (a > u32(31)) { x } else { u32(31) } },
 A32 => { if (a > u32(32)) { a } else { u32(32) } },
 A33(x) => { if (a > u32(33)) { x } else { u32(33) } },
 A34 => { if (a > u32(34)) { a } else { u32(34) } },
 A35(x) => { if (a > u32(35)) { x } else { u32(35) } },
 A36 => { if (a > u32(36)) { a } else { u32(36) } },
 A37(x) => { if (a > u32(37)) { x } else { u32(37) } },
 A38 => { if (a > u32(38)) { a } else { u32(38) } },
 A39(x) => { if (a > u32(39)) { x } else { u32(39) } },
 A40 => { if (a > u32(40)) { a } else { u32(40) } },
 A41(x) => { if (a > u32(41)) { x } else { u32(41) } },
 A42 => { if (a > u32(42)) { a } else { u32(42) } },
 A43(x) => { if (a > u32(43)) { x } else { u32(43) } },
 A44 => { if (a > u32(44)) { a } else { u32(44) } },
 A45(x) => { if (a > u32(45)) { x } else { u32(45) } },
 A46 => { if (a > u32(46)) { a } else { u32(46) } },
 A47(x) => { if (a > u32(47)) { x } else { u32(47) } },
 A48 => { if (a > u32(48)) { a } else { u32(48) } },
 A49(x) => { if (a > u32(49)) { x } else { u32(49) } },
 A50 => { if (a > u32(50)) { a } else { u32(50) } },
 A51(x) => { if (a > u32(51)) { x } else { u32(51) } },
 A52 => { if (a > u32(52)) { a } else { u32(52) } },
 A53(x) => { if (a > u32(53)) { x } else { u32(53) } },
 A54 => { if (a > u32(54)) { a } else { u32(54) } },
 A55(x) => { if (a > u32(55)) { x } else { u32(55) } },
 A56 => { if (a > u32(56)) { a } else { u32(56) } },
 A57(x) => { if (a > u32(57)) { x } else { u32(57) } },
 A58 => { if (a > u32(58)) { a } else { u32(58) } },
 A59(x) => { if (a > u32(59)) { x } else { u32(59) } },
 A60 => { if (a > u32(60)) { a } else { u32(60) } },
 A61(x) => { if (a > u32(61)) { x } else { u32(61) } },
 A62 => { if (a > u32(62)) { a } else { u32(62) } },
 A63(x) => { if (a > u32(63)) { x } else { u32(63) } },
 }
}
export(c) fn run(c: u32, a: u32) -> u32 { go(op(c), a) }
