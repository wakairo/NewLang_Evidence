fn get46(a: ref<read,Array<u16,48>>, i: usize) -> u16 { assert(i < usize(48));
 read(element(array_span(a), i)) }
fn find30(a: ref<read,Array<usize,18>>, c: usize) -> usize { let s = array_span(a);
 loop (i = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == c) { break i;
   } else { continue(i + usize(1));
  } } else { break i;
} } }
fn stage63() -> unit { let t20 = Array<usize,4>{usize(14), usize(44), usize(39), usize(1)};
 let n23 = if (coin()) { usize(44) } else { usize(0) };
 let v25 = loan_read(t20) { |q24| find22(q24, n23) };
 let v28 = loan_read(t20) { |q26| get27(q26, v25) };
 let t7 = Array<u8,256>{u8(6), u8(38), u8(66), u8(58), u8(61), u8(66), u8(82), u8(48), u8(49), u8(23), u8(7), u8(78), u8(52), u8(27), u8(57), u8(11), u8(32), u8(3), u8(40), u8(95), u8(60), u8(87), u8(90), u8(85), u8(26), u8(60), u8(17), u8(96), u8(83), u8(81), u8(20), u8(76), u8(11), u8(71), u8(89), u8(43), u8(84), u8(1), u8(55), u8(91), u8(58), u8(24), u8(79), u8(47), u8(33), u8(93), u8(2), u8(49), u8(23), u8(1), u8(40), u8(39), u8(41), u8(11), u8(96), u8(95), u8(92), u8(42), u8(36), u8(75), u8(47), u8(57), u8(63), u8(66), u8(98), u8(25), u8(7), u8(86), u8(13), u8(39), u8(29), u8(68), u8(71), u8(6), u8(40), u8(12), u8(50), u8(17), u8(95), u8(3), u8(76), u8(59), u8(76), u8(31), u8(26), u8(26), u8(87), u8(14), u8(64), u8(59), u8(89), u8(18), u8(73), u8(42), u8(6), u8(60), u8(37), u8(73), u8(84), u8(26), u8(94), u8(28), u8(17), u8(49), u8(69), u8(24), u8(49), u8(12), u8(78), u8(98), u8(98), u8(96), u8(53), u8(72), u8(37), u8(92), u8(28), u8(81), u8(81), u8(87), u8(97), u8(37), u8(13), u8(23), u8(2), u8(7), u8(18), u8(23), u8(70), u8(12), u8(83), u8(9), u8(6), u8(59), u8(28), u8(77), u8(90), u8(12), u8(40), u8(59), u8(85), u8(75), u8(80), u8(95), u8(3), u8(92), u8(21), u8(53), u8(40), u8(91), u8(58), u8(50), u8(59), u8(81), u8(85), u8(64), u8(70), u8(92), u8(87), u8(20), u8(98), u8(16), u8(77), u8(19), u8(46), u8(27), u8(58), u8(24), u8(48), u8(70), u8(38), u8(9), u8(46), u8(53), u8(33), u8(26), u8(11), u8(18), u8(27), u8(42), u8(27), u8(47), u8(37), u8(26), u8(25), u8(15), u8(65), u8(17), u8(40), u8(74), u8(86), u8(48), u8(87), u8(35), u8(91), u8(55), u8(30), u8(70), u8(36), u8(2), u8(19), u8(17), u8(36), u8(7), u8(19), u8(28), u8(4), u8(90), u8(29), u8(32), u8(40), u8(36), u8(7), u8(47), u8(33), u8(86), u8(38), u8(70), u8(70), u8(54), u8(59), u8(36), u8(9), u8(38), u8(76), u8(20), u8(57), u8(56), u8(67), u8(12), u8(14), u8(77), u8(14), u8(13), u8(80), u8(17), u8(21), u8(89), u8(17), u8(16), u8(91), u8(6), u8(11), u8(84), u8(69), u8(82), u8(98), u8(11), u8(98), u8(5), u8(63), u8(46), u8(31), u8(65), u8(23), u8(40)};
 let n10 = if (coin()) { usize(15) } else { usize(0) };
 let v11 = loan_read(t7) { |q9| get8(q9, n10) };
 let t12 = Array<u8,128>{u8(24), u8(15), u8(36), u8(19), u8(6), u8(48), u8(11), u8(58), u8(42), u8(73), u8(80), u8(40), u8(5), u8(58), u8(56), u8(58), u8(57), u8(44), u8(3), u8(61), u8(25), u8(26), u8(8), u8(68), u8(84), u8(51), u8(65), u8(30), u8(35), u8(83), u8(57), u8(96), u8(84), u8(42), u8(72), u8(11), u8(86), u8(87), u8(15), u8(24), u8(67), u8(89), u8(95), u8(28), u8(46), u8(21), u8(19), u8(46), u8(46), u8(94), u8(73), u8(92), u8(5), u8(23), u8(77), u8(70), u8(73), u8(81), u8(87), u8(30), u8(69), u8(60), u8(67), u8(28), u8(31), u8(79), u8(29), u8(94), u8(26), u8(44), u8(33), u8(49), u8(32), u8(64), u8(4), u8(94), u8(32), u8(4), u8(85), u8(51), u8(81), u8(70), u8(73), u8(15), u8(98), u8(85), u8(73), u8(61), u8(98), u8(68), u8(96), u8(18), u8(85), u8(29), u8(44), u8(52), u8(29), u8(50), u8(75), u8(17), u8(46), u8(11), u8(65), u8(53), u8(50), u8(17), u8(90), u8(73), u8(93), u8(75), u8(22), u8(79), u8(8), u8(26), u8(11), u8(15), u8(49), u8(7), u8(98), u8(15), u8(36), u8(8), u8(91), u8(91), u8(92), u8(82), u8(18), u8(81)};
 let n14 = if (coin()) { u8(0) } else { u8(42) };
 let v16 = loan_read(t12) { |q15| find13(q15, n14) };
 let v19 = loan_read(t12) { |q17| get18(q17, v16) };
 let t37 = Array<u8,5>{u8(17), u8(8), u8(45), u8(3), u8(96)};
 let n39 = if (coin()) { u8(17) } else { u8(0) };
 let v41 = loan_read(t37) { |q40| find38(q40, n39) };
 let v44 = loan_read(t37) { |q42| let s43 = array_span(q42);
  if (v41 >= len(s43)) { u8(0) } else { read(element(s43, v41)) } };
 unit }
fn get51(a: ref<read,Array<u8,12>>, i: usize) -> u8 { assert(i < usize(12));
 read(element(array_span(a), i)) }
fn get3(a: ref<read,Array<u8,200>>, i: usize) -> u8 { get2(a, i) }
fn find56(a: ref<read,Array<u16,64>>, c: u16) -> usize { let s = array_span(a);
 loop (i = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == c) { break i;
   } else { continue(i + usize(1));
  } } else { break i;
} } }
fn main() -> unit { stage63();
 stage64();
 stage65();
 unit }
fn find13(a: ref<read,Array<u8,128>>, c: u8) -> usize { let s = array_span(a);
 loop (i = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == c) { break i;
   } else { continue(i + usize(1));
  } } else { break i;
} } }
fn get47(a: ref<read,Array<u16,48>>, i: usize) -> u16 { get46(a, i) }
fn get27(a: ref<read,Array<usize,4>>, i: usize) -> usize { let s = array_span(a);
 if (i >= usize(4)) { return usize(0);
 } else { unit };
 read(element(s, i)) }
fn get18(a: ref<read,Array<u8,128>>, i: usize) -> u8 { let s = array_span(a);
 if (i >= len(s)) { u8(0) } else { read(element(s, i)) } }
fn stage64() -> unit { let t45 = Array<u16,48>{u16(35), u16(52), u16(34), u16(66), u16(59), u16(69), u16(1), u16(16), u16(85), u16(61), u16(48), u16(28), u16(4), u16(14), u16(13), u16(94), u16(3), u16(2), u16(24), u16(40), u16(3), u16(99), u16(48), u16(22), u16(97), u16(77), u16(25), u16(41), u16(83), u16(88), u16(76), u16(95), u16(10), u16(64), u16(44), u16(67), u16(5), u16(61), u16(76), u16(39), u16(28), u16(53), u16(63), u16(71), u16(73), u16(57), u16(65), u16(63)};
 let v49 = loan_read(t45) { |q48| get47(q48, usize(0)) };
 assert(v49 == u16(35));
 let t1 = Array<u8,200>{u8(20), u8(31), u8(30), u8(83), u8(12), u8(64), u8(76), u8(98), u8(92), u8(36), u8(36), u8(94), u8(66), u8(87), u8(68), u8(90), u8(98), u8(76), u8(3), u8(68), u8(32), u8(2), u8(18), u8(41), u8(74), u8(63), u8(70), u8(34), u8(35), u8(55), u8(58), u8(42), u8(17), u8(40), u8(75), u8(21), u8(18), u8(13), u8(82), u8(7), u8(54), u8(51), u8(22), u8(25), u8(96), u8(19), u8(6), u8(3), u8(61), u8(14), u8(20), u8(99), u8(51), u8(55), u8(5), u8(84), u8(6), u8(98), u8(96), u8(65), u8(56), u8(39), u8(80), u8(49), u8(11), u8(20), u8(94), u8(45), u8(59), u8(59), u8(88), u8(6), u8(91), u8(39), u8(15), u8(43), u8(39), u8(58), u8(71), u8(64), u8(78), u8(27), u8(18), u8(91), u8(71), u8(17), u8(15), u8(82), u8(25), u8(34), u8(33), u8(58), u8(79), u8(51), u8(53), u8(11), u8(43), u8(5), u8(45), u8(7), u8(62), u8(33), u8(42), u8(51), u8(38), u8(19), u8(72), u8(66), u8(12), u8(33), u8(22), u8(12), u8(40), u8(55), u8(4), u8(19), u8(90), u8(32), u8(27), u8(58), u8(34), u8(65), u8(44), u8(25), u8(46), u8(53), u8(53), u8(68), u8(93), u8(98), u8(45), u8(4), u8(37), u8(52), u8(48), u8(74), u8(33), u8(51), u8(82), u8(53), u8(24), u8(4), u8(13), u8(37), u8(51), u8(23), u8(2), u8(55), u8(22), u8(3), u8(66), u8(98), u8(49), u8(56), u8(83), u8(58), u8(31), u8(27), u8(60), u8(81), u8(14), u8(78), u8(32), u8(97), u8(73), u8(66), u8(28), u8(39), u8(9), u8(71), u8(19), u8(14), u8(96), u8(46), u8(13), u8(90), u8(33), u8(20), u8(13), u8(17), u8(53), u8(92), u8(44), u8(63), u8(38), u8(53), u8(11), u8(15), u8(91), u8(6), u8(99), u8(53), u8(87), u8(9), u8(29), u8(63), u8(96), u8(44), u8(62), u8(60)};
 let n5 = if (coin()) { usize(136) } else { usize(0) };
 let v6 = loan_read(t1) { |q4| get3(q4, n5) };
 unit }
fn find38(a: ref<read,Array<u8,5>>, c: u8) -> usize { let s = array_span(a);
 loop (i = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == c) { break i;
   } else { continue(i + usize(1));
  } } else { break i;
} } }
fn find21(a: ref<read,Array<usize,4>>, c: usize) -> usize { let s = array_span(a);
 loop (i = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == c) { break i;
   } else { continue(i + usize(1));
  } } else { break i;
} } }
fn stage65() -> unit { let t55 = Array<u16,64>{u16(24), u16(26), u16(34), u16(49), u16(45), u16(99), u16(69), u16(63), u16(93), u16(30), u16(4), u16(85), u16(12), u16(57), u16(14), u16(67), u16(72), u16(41), u16(27), u16(48), u16(50), u16(15), u16(81), u16(6), u16(91), u16(38), u16(90), u16(38), u16(45), u16(70), u16(35), u16(67), u16(2), u16(27), u16(34), u16(94), u16(93), u16(60), u16(92), u16(50), u16(47), u16(90), u16(84), u16(92), u16(64), u16(84), u16(29), u16(78), u16(55), u16(22), u16(96), u16(37), u16(74), u16(48), u16(63), u16(69), u16(43), u16(32), u16(45), u16(18), u16(16), u16(27), u16(73), u16(60)};
 let n57 = if (coin()) { u16(0) } else { u16(94) };
 let v59 = loan_read(t55) { |q58| find56(q58, n57) };
 let v62 = loan_read(t55) { |q60| get61(q60, v59) };
 let t50 = Array<u8,12>{u8(22), u8(32), u8(53), u8(45), u8(54), u8(90), u8(86), u8(87), u8(91), u8(42), u8(92), u8(33)};
 let n53 = if (coin()) { usize(9) } else { usize(0) };
 let v54 = loan_read(t50) { |q52| get51(q52, n53) };
 let t29 = Array<usize,18>{usize(18), usize(64), usize(54), usize(5), usize(1), usize(9), usize(46), usize(76), usize(24), usize(62), usize(4), usize(42), usize(57), usize(3), usize(25), usize(41), usize(25), usize(26)};
 let n31 = if (coin()) { usize(0) } else { usize(25) };
 let v33 = loan_read(t29) { |q32| find30(q32, n31) };
 let v36 = loan_read(t29) { |q34| get35(q34, v33) };
 unit }
fn get35(a: ref<read,Array<usize,18>>, i: usize) -> usize { let s = array_span(a);
 if (i >= usize(18)) { return usize(0);
 } else { unit };
 read(element(s, i)) }
fn coin() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g;
   deallocate(allocation, raw);
   true }, } }
fn get8(a: ref<read,Array<u8,256>>, i: usize) -> u8 { assert(i < usize(256));
 read(element(array_span(a), i)) }
fn get61(a: ref<read,Array<u16,64>>, i: usize) -> u16 { let s = array_span(a);
 if (i >= len(s)) { u16(0) } else { read(element(s, i)) } }
fn find22(a: ref<read,Array<usize,4>>, c: usize) -> usize { find21(a, c) }
fn get2(a: ref<read,Array<u8,200>>, i: usize) -> u8 { assert(i < usize(200));
 read(element(array_span(a), i)) }
