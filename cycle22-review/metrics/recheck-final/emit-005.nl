struct Frost { amber: Option<ptr<Frost>>, inlet: u8 }
fn main() -> unit { stage76();
 stage77();
 stage78();
 stage79();
 unit }
fn copy50(a: ref<read,Array<usize,7>>, b: ref<write,Array<usize,6>>, n: usize) -> unit { let s = array_span(a);
 let t = array_span(b);
 let ok49 = usize(6) >= n;
 if (ok49) { loop (i = usize(0)) { if (i < n) { let y = read(element(s, i));
    store(element(t, i), y);
    continue(i + usize(1));
   } else { break unit;
 } } } else { unit } }
fn copy56(a: ref<read,Array<u16,31>>, b: ref<write,Array<u16,29>>, n: usize) -> unit { let s = array_span(a);
 let t = array_span(b);
 if (n > usize(29)) { unit } else { loop (i = usize(0)) { if (i < n) { let y = read(element(s, i));
    store(element(t, i), y);
    continue(i + usize(1));
   } else { break unit;
} } } }
fn stage76() -> unit { let t64 = Array<u8,256>{u8(1), u8(76), u8(87), u8(96), u8(90), u8(4), u8(60), u8(32), u8(96), u8(79), u8(61), u8(22), u8(21), u8(76), u8(75), u8(13), u8(18), u8(77), u8(18), u8(98), u8(97), u8(28), u8(32), u8(87), u8(49), u8(2), u8(12), u8(6), u8(19), u8(61), u8(56), u8(90), u8(47), u8(22), u8(69), u8(95), u8(83), u8(38), u8(51), u8(1), u8(45), u8(29), u8(83), u8(8), u8(17), u8(72), u8(78), u8(5), u8(43), u8(32), u8(35), u8(51), u8(43), u8(12), u8(67), u8(13), u8(59), u8(40), u8(6), u8(35), u8(32), u8(94), u8(29), u8(69), u8(55), u8(65), u8(30), u8(8), u8(32), u8(52), u8(60), u8(78), u8(94), u8(9), u8(87), u8(38), u8(11), u8(15), u8(73), u8(33), u8(96), u8(18), u8(37), u8(83), u8(3), u8(43), u8(82), u8(21), u8(1), u8(2), u8(99), u8(42), u8(34), u8(94), u8(15), u8(42), u8(38), u8(23), u8(78), u8(69), u8(4), u8(23), u8(10), u8(29), u8(5), u8(21), u8(4), u8(7), u8(13), u8(84), u8(60), u8(26), u8(19), u8(5), u8(84), u8(10), u8(14), u8(93), u8(90), u8(23), u8(57), u8(47), u8(34), u8(19), u8(2), u8(32), u8(86), u8(77), u8(70), u8(91), u8(74), u8(21), u8(7), u8(21), u8(53), u8(78), u8(84), u8(79), u8(36), u8(88), u8(41), u8(69), u8(29), u8(36), u8(46), u8(85), u8(83), u8(96), u8(11), u8(63), u8(68), u8(82), u8(65), u8(32), u8(70), u8(42), u8(85), u8(52), u8(6), u8(11), u8(60), u8(74), u8(20), u8(48), u8(44), u8(40), u8(64), u8(72), u8(53), u8(58), u8(9), u8(8), u8(58), u8(79), u8(40), u8(81), u8(34), u8(26), u8(44), u8(24), u8(28), u8(35), u8(76), u8(36), u8(10), u8(3), u8(78), u8(99), u8(60), u8(23), u8(3), u8(98), u8(77), u8(88), u8(79), u8(39), u8(8), u8(33), u8(49), u8(19), u8(10), u8(98), u8(26), u8(61), u8(96), u8(85), u8(86), u8(20), u8(93), u8(95), u8(68), u8(13), u8(76), u8(26), u8(19), u8(75), u8(81), u8(68), u8(58), u8(82), u8(7), u8(35), u8(6), u8(69), u8(48), u8(35), u8(70), u8(2), u8(48), u8(3), u8(14), u8(2), u8(39), u8(53), u8(96), u8(75), u8(15), u8(61), u8(20), u8(51), u8(68), u8(94), u8(11), u8(71), u8(65), u8(55), u8(96), u8(32), u8(66), u8(89), u8(20), u8(99), u8(98), u8(93), u8(64), u8(32)};
 let t65 = Array<u8,256>{u8(39), u8(41), u8(45), u8(40), u8(67), u8(30), u8(35), u8(9), u8(18), u8(78), u8(67), u8(86), u8(9), u8(95), u8(95), u8(51), u8(35), u8(2), u8(39), u8(9), u8(20), u8(99), u8(78), u8(60), u8(19), u8(18), u8(28), u8(90), u8(19), u8(49), u8(13), u8(86), u8(22), u8(70), u8(41), u8(96), u8(74), u8(11), u8(46), u8(74), u8(55), u8(36), u8(27), u8(43), u8(34), u8(66), u8(66), u8(61), u8(96), u8(63), u8(57), u8(28), u8(26), u8(78), u8(74), u8(69), u8(14), u8(18), u8(83), u8(25), u8(96), u8(14), u8(32), u8(51), u8(8), u8(10), u8(93), u8(1), u8(4), u8(15), u8(7), u8(74), u8(77), u8(56), u8(12), u8(69), u8(35), u8(23), u8(26), u8(91), u8(2), u8(35), u8(99), u8(64), u8(95), u8(99), u8(99), u8(91), u8(50), u8(78), u8(37), u8(30), u8(22), u8(65), u8(1), u8(2), u8(96), u8(76), u8(58), u8(20), u8(53), u8(65), u8(61), u8(62), u8(26), u8(14), u8(43), u8(57), u8(76), u8(50), u8(26), u8(95), u8(70), u8(32), u8(4), u8(89), u8(83), u8(53), u8(9), u8(40), u8(60), u8(92), u8(24), u8(54), u8(3), u8(32), u8(29), u8(22), u8(22), u8(45), u8(90), u8(39), u8(56), u8(32), u8(35), u8(85), u8(71), u8(93), u8(6), u8(20), u8(9), u8(82), u8(68), u8(36), u8(77), u8(54), u8(89), u8(94), u8(6), u8(36), u8(38), u8(46), u8(90), u8(21), u8(26), u8(60), u8(3), u8(73), u8(26), u8(71), u8(19), u8(48), u8(57), u8(22), u8(89), u8(30), u8(61), u8(1), u8(64), u8(53), u8(55), u8(69), u8(91), u8(50), u8(67), u8(66), u8(39), u8(43), u8(18), u8(86), u8(44), u8(20), u8(7), u8(41), u8(51), u8(28), u8(27), u8(10), u8(14), u8(92), u8(26), u8(87), u8(70), u8(29), u8(39), u8(86), u8(13), u8(45), u8(82), u8(79), u8(69), u8(8), u8(35), u8(77), u8(81), u8(33), u8(88), u8(26), u8(4), u8(34), u8(35), u8(19), u8(35), u8(39), u8(17), u8(13), u8(35), u8(88), u8(55), u8(61), u8(40), u8(12), u8(55), u8(50), u8(72), u8(7), u8(41), u8(61), u8(24), u8(12), u8(30), u8(85), u8(6), u8(27), u8(77), u8(14), u8(86), u8(19), u8(20), u8(19), u8(41), u8(75), u8(25), u8(48), u8(44), u8(47), u8(4), u8(58), u8(84), u8(69), u8(81), u8(30), u8(35), u8(23), u8(12), u8(83)};
 let n69 = if (coin()) { usize(256) } else { if (coin()) { usize(257) } else { usize(0) } };
 loan_read(t64) { |q66| loan_write(t65) { |q67| copy68(q66, q67, n69) } };
 let t25 = Array<u16,16>{u16(38), u16(90), u16(27), u16(14), u16(46), u16(5), u16(33), u16(78), u16(21), u16(26), u16(6), u16(79), u16(70), u16(60), u16(33), u16(57)};
 let t26 = Array<u16,16>{u16(57), u16(4), u16(79), u16(49), u16(52), u16(12), u16(83), u16(94), u16(56), u16(84), u16(35), u16(25), u16(95), u16(4), u16(25), u16(31)};
 let n31 = if (coin()) { usize(17) } else { if (coin()) { usize(0) } else { usize(16) } };
 loan_read(t25) { |q27| loan_write(t26) { |q28| copy30(q27, q28, n31) } };
 unit }
fn copy30(a: ref<read,Array<u16,16>>, b: ref<write,Array<u16,16>>, n: usize) -> unit { let s = array_span(a);
 let t = array_span(b);
 let ok29 = n <= usize(16);
 if (ok29) { loop (i = usize(0)) { if (i < n) { let y = read(element(s, i));
    store(element(t, i), y);
    continue(i + usize(1));
   } else { break unit;
 } } } else { unit } }
fn stage79() -> unit { let t70 = Array<u8,32>{u8(9), u8(71), u8(70), u8(2), u8(88), u8(34), u8(50), u8(36), u8(23), u8(18), u8(71), u8(6), u8(94), u8(12), u8(91), u8(65), u8(65), u8(9), u8(77), u8(82), u8(9), u8(43), u8(31), u8(5), u8(47), u8(16), u8(15), u8(76), u8(35), u8(49), u8(9), u8(13)};
 let t71 = Array<u8,31>{u8(37), u8(6), u8(71), u8(75), u8(32), u8(39), u8(16), u8(97), u8(85), u8(98), u8(33), u8(28), u8(28), u8(80), u8(15), u8(23), u8(68), u8(39), u8(35), u8(21), u8(93), u8(63), u8(82), u8(99), u8(69), u8(48), u8(20), u8(67), u8(99), u8(99), u8(95)};
 let n75 = if (coin()) { usize(31) } else { if (coin()) { usize(32) } else { usize(0) } };
 loan_read(t70) { |q72| loan_write(t71) { |q73| copy74(q72, q73, n75) } };
 let t38 = Array<u32,33>{u32(18), u32(95), u32(60), u32(47), u32(72), u32(24), u32(72), u32(12), u32(27), u32(39), u32(86), u32(41), u32(86), u32(11), u32(13), u32(14), u32(62), u32(56), u32(86), u32(79), u32(18), u32(63), u32(7), u32(51), u32(18), u32(29), u32(23), u32(10), u32(98), u32(94), u32(98), u32(20), u32(33)};
 let t39 = Array<u32,36>{u32(56), u32(56), u32(5), u32(70), u32(33), u32(61), u32(65), u32(48), u32(62), u32(31), u32(86), u32(78), u32(93), u32(35), u32(61), u32(82), u32(62), u32(59), u32(76), u32(19), u32(36), u32(52), u32(99), u32(27), u32(8), u32(92), u32(57), u32(87), u32(29), u32(7), u32(58), u32(77), u32(37), u32(73), u32(83), u32(74)};
 let n44 = if (coin()) { usize(34) } else { if (coin()) { usize(0) } else { usize(33) } };
 loan_read(t38) { |q40| loan_write(t39) { |q41| copy43(q40, q41, n44) } };
 let t19 = Array<usize,24>{usize(47), usize(69), usize(84), usize(26), usize(38), usize(88), usize(59), usize(42), usize(47), usize(99), usize(51), usize(86), usize(8), usize(14), usize(44), usize(85), usize(65), usize(43), usize(30), usize(97), usize(16), usize(33), usize(97), usize(9)};
 let t20 = Array<usize,22>{usize(45), usize(32), usize(52), usize(37), usize(24), usize(14), usize(2), usize(25), usize(94), usize(79), usize(80), usize(10), usize(14), usize(10), usize(21), usize(70), usize(24), usize(96), usize(14), usize(37), usize(69), usize(25)};
 let n24 = if (coin()) { usize(23) } else { if (coin()) { usize(22) } else { usize(0) } };
 loan_read(t19) { |q21| loan_write(t20) { |q22| copy23(q21, q22, n24) } };
 unit }
fn stage77() -> unit { let v11 = work5(u8(98));
 assert(v11 == u8(98));
 let v12 = work10(u8(26));
 assert(v12 == u8(26));
 let v13 = work5(u8(17));
 assert(v13 == u8(17));
 let v14 = work5(u8(77));
 assert(v14 == u8(77));
 let v15 = work5(u8(42));
 assert(v15 == u8(42));
 let v16 = work5(u8(39));
 assert(v16 == u8(39));
 let v17 = work5(u8(14));
 assert(v17 == u8(14));
 let v18 = work5(u8(9));
 assert(v18 == u8(9));
 unit }
fn copy43(a: ref<read,Array<u32,33>>, b: ref<write,Array<u32,36>>, n: usize) -> unit { let s = array_span(a);
 let t = array_span(b);
 let ok42 = n <= usize(33);
 if (ok42) { loop (i = usize(0)) { if (i < n) { let y = read(element(s, i));
    store(element(t, i), y);
    continue(i + usize(1));
   } else { break unit;
 } } } else { unit } }
fn copy74(a: ref<read,Array<u8,32>>, b: ref<write,Array<u8,31>>, n: usize) -> unit { let s = array_span(a);
 let t = array_span(b);
 if (n > usize(31)) { return unit;
 } else { unit };
 loop (i = usize(0)) { if (i < n) { let y = read(element(s, i));
   store(element(t, i), y);
   continue(i + usize(1));
  } else { break unit;
} } }
fn work5(v: u8) -> u8 { match try_allocate_one<Frost>() { None => { v }, Some(g) => { let d = lifetime_domain();
   let OneBacking { allocation, raw } = g;
   let al = allocation;
   let sl4 = into_slot<Frost>(raw);
   let p = loan_read(d) { |s3| initialize(sl4, Frost { inlet: v, amber: Option<ptr<Frost>>::None }, s3) };
   let w = loan_read(d) { |s| let r = ref_from_ptr(read, p, s);
    read(r@inlet) };
   let e1 = loan_exclusive_read(d) { |z2| destroy(p, z2) };
   deallocate(al, erase_slot<Frost>(e1));
   finalize_domain(d);
   w }, } }
fn copy23(a: ref<read,Array<usize,24>>, b: ref<write,Array<usize,22>>, n: usize) -> unit { let s = array_span(a);
 let t = array_span(b);
 if (n > usize(22)) { return unit;
 } else { unit };
 loop (i = usize(0)) { if (i < n) { let y = read(element(s, i));
   store(element(t, i), y);
   continue(i + usize(1));
  } else { break unit;
} } }
fn copy68(a: ref<read,Array<u8,256>>, b: ref<write,Array<u8,256>>, n: usize) -> unit { let s = array_span(a);
 let t = array_span(b);
 if (n > usize(256)) { unit } else { loop (i = usize(0)) { if (i < n) { let y = read(element(s, i));
    store(element(t, i), y);
    continue(i + usize(1));
   } else { break unit;
} } } }
fn copy62(a: ref<read,Array<u8,200>>, b: ref<write,Array<u8,199>>, n: usize) -> unit { let s = array_span(a);
 let t = array_span(b);
 if (n <= usize(199)) { loop (i = usize(0)) { if (i < n) { let y = read(element(s, i));
    store(element(t, i), y);
    continue(i + usize(1));
   } else { break unit;
 } } } else { unit } }
fn copy36(a: ref<read,Array<usize,5>>, b: ref<write,Array<usize,3>>, n: usize) -> unit { let s = array_span(a);
 let t = array_span(b);
 if (n > usize(3)) { return unit;
 } else { unit };
 loop (i = usize(0)) { if (i < n) { let y = read(element(s, i));
   store(element(t, i), y);
   continue(i + usize(1));
  } else { break unit;
} } }
fn stage78() -> unit { let t45 = Array<usize,7>{usize(95), usize(92), usize(32), usize(41), usize(28), usize(13), usize(68)};
 let t46 = Array<usize,6>{usize(75), usize(9), usize(51), usize(31), usize(66), usize(3)};
 let n51 = if (coin()) { usize(6) } else { if (coin()) { usize(0) } else { usize(7) } };
 loan_read(t45) { |q47| loan_write(t46) { |q48| copy50(q47, q48, n51) } };
 let t52 = Array<u16,31>{u16(1), u16(47), u16(63), u16(49), u16(47), u16(62), u16(70), u16(18), u16(70), u16(40), u16(77), u16(54), u16(66), u16(74), u16(58), u16(10), u16(58), u16(84), u16(42), u16(2), u16(59), u16(74), u16(55), u16(34), u16(22), u16(37), u16(37), u16(60), u16(52), u16(26), u16(53)};
 let t53 = Array<u16,29>{u16(74), u16(64), u16(99), u16(56), u16(77), u16(62), u16(1), u16(36), u16(35), u16(39), u16(60), u16(24), u16(68), u16(90), u16(24), u16(69), u16(16), u16(39), u16(56), u16(21), u16(54), u16(56), u16(81), u16(58), u16(33), u16(94), u16(20), u16(5), u16(27)};
 let n57 = if (coin()) { usize(0) } else { if (coin()) { usize(29) } else { usize(30) } };
 loan_read(t52) { |q54| loan_write(t53) { |q55| copy56(q54, q55, n57) } };
 let t32 = Array<usize,5>{usize(84), usize(64), usize(55), usize(29), usize(19)};
 let t33 = Array<usize,3>{usize(82), usize(53), usize(84)};
 let n37 = if (coin()) { usize(0) } else { if (coin()) { usize(4) } else { usize(3) } };
 loan_read(t32) { |q34| loan_write(t33) { |q35| copy36(q34, q35, n37) } };
 let t58 = Array<u8,200>{u8(30), u8(37), u8(35), u8(71), u8(93), u8(13), u8(66), u8(54), u8(68), u8(73), u8(28), u8(78), u8(33), u8(99), u8(53), u8(44), u8(65), u8(6), u8(79), u8(26), u8(11), u8(73), u8(78), u8(30), u8(5), u8(86), u8(86), u8(6), u8(75), u8(53), u8(1), u8(35), u8(37), u8(71), u8(15), u8(74), u8(23), u8(80), u8(14), u8(98), u8(96), u8(62), u8(36), u8(44), u8(85), u8(16), u8(50), u8(28), u8(95), u8(40), u8(33), u8(21), u8(63), u8(42), u8(15), u8(74), u8(94), u8(10), u8(34), u8(66), u8(66), u8(41), u8(75), u8(55), u8(21), u8(77), u8(61), u8(36), u8(4), u8(69), u8(88), u8(12), u8(54), u8(22), u8(56), u8(88), u8(20), u8(66), u8(10), u8(66), u8(84), u8(84), u8(54), u8(25), u8(81), u8(7), u8(61), u8(56), u8(15), u8(35), u8(59), u8(85), u8(79), u8(38), u8(15), u8(9), u8(28), u8(25), u8(69), u8(26), u8(76), u8(43), u8(9), u8(3), u8(12), u8(85), u8(39), u8(3), u8(97), u8(83), u8(75), u8(7), u8(74), u8(37), u8(27), u8(87), u8(11), u8(41), u8(23), u8(76), u8(81), u8(70), u8(51), u8(66), u8(75), u8(89), u8(73), u8(96), u8(46), u8(51), u8(48), u8(50), u8(5), u8(59), u8(72), u8(54), u8(15), u8(52), u8(96), u8(66), u8(6), u8(46), u8(66), u8(51), u8(70), u8(38), u8(5), u8(12), u8(21), u8(11), u8(10), u8(14), u8(67), u8(34), u8(16), u8(42), u8(81), u8(87), u8(69), u8(56), u8(10), u8(69), u8(85), u8(76), u8(1), u8(86), u8(78), u8(76), u8(28), u8(99), u8(50), u8(60), u8(49), u8(51), u8(32), u8(56), u8(27), u8(96), u8(71), u8(63), u8(49), u8(30), u8(13), u8(73), u8(26), u8(24), u8(5), u8(50), u8(82), u8(77), u8(6), u8(89), u8(1), u8(48), u8(94), u8(21), u8(62), u8(96), u8(84), u8(13)};
 let t59 = Array<u8,199>{u8(36), u8(70), u8(85), u8(10), u8(74), u8(85), u8(48), u8(17), u8(15), u8(33), u8(25), u8(37), u8(29), u8(12), u8(15), u8(79), u8(84), u8(20), u8(50), u8(42), u8(92), u8(36), u8(68), u8(40), u8(4), u8(32), u8(33), u8(24), u8(78), u8(46), u8(63), u8(20), u8(16), u8(74), u8(12), u8(22), u8(80), u8(58), u8(72), u8(38), u8(99), u8(42), u8(72), u8(99), u8(47), u8(55), u8(71), u8(99), u8(1), u8(96), u8(28), u8(83), u8(17), u8(38), u8(22), u8(46), u8(19), u8(9), u8(34), u8(91), u8(37), u8(19), u8(32), u8(41), u8(41), u8(87), u8(58), u8(31), u8(39), u8(19), u8(49), u8(45), u8(72), u8(49), u8(53), u8(44), u8(78), u8(49), u8(98), u8(50), u8(34), u8(40), u8(5), u8(81), u8(88), u8(38), u8(77), u8(45), u8(11), u8(30), u8(44), u8(10), u8(50), u8(29), u8(81), u8(45), u8(51), u8(66), u8(29), u8(37), u8(70), u8(65), u8(13), u8(77), u8(60), u8(57), u8(24), u8(42), u8(54), u8(43), u8(36), u8(83), u8(30), u8(92), u8(86), u8(29), u8(9), u8(82), u8(36), u8(47), u8(91), u8(81), u8(43), u8(35), u8(17), u8(51), u8(2), u8(56), u8(71), u8(94), u8(84), u8(22), u8(93), u8(64), u8(41), u8(98), u8(5), u8(11), u8(41), u8(25), u8(56), u8(65), u8(79), u8(6), u8(26), u8(91), u8(7), u8(15), u8(69), u8(84), u8(91), u8(38), u8(78), u8(45), u8(55), u8(34), u8(41), u8(25), u8(91), u8(92), u8(16), u8(31), u8(44), u8(50), u8(49), u8(85), u8(87), u8(74), u8(1), u8(53), u8(58), u8(11), u8(48), u8(42), u8(97), u8(50), u8(89), u8(10), u8(37), u8(13), u8(27), u8(21), u8(47), u8(88), u8(70), u8(98), u8(62), u8(42), u8(97), u8(16), u8(12), u8(34), u8(17), u8(51), u8(55), u8(83), u8(43), u8(86), u8(22)};
 let n63 = if (coin()) { usize(199) } else { if (coin()) { usize(200) } else { usize(0) } };
 loan_read(t58) { |q60| loan_write(t59) { |q61| copy62(q60, q61, n63) } };
 unit }
fn work10(v: u8) -> u8 { let g = match try_allocate_one<Frost>() { None => { return v;
  }, Some(k) => { k }, };
 let d = lifetime_domain();
 let OneBacking { allocation, raw } = g;
 let al = allocation;
 let sl9 = into_slot<Frost>(raw);
 let p = loan_read(d) { |s8| initialize(sl9, Frost { inlet: v, amber: Option<ptr<Frost>>::None }, s8) };
 let e6 = loan_exclusive_read(d) { |z7| destroy(p, z7) };
 deallocate(al, erase_slot<Frost>(e6));
 let w = loan_read(d) { |s| let r = ref_from_ptr(read, p, s);
  read(r@inlet) };
 finalize_domain(d);
 w }
fn coin() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g;
   deallocate(allocation, raw);
   true }, } }
