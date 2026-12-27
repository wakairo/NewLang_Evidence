// The usual test before a sum of two numbers with a sign. The same with u64 is accepted.
fn plus(a: i64, b: i64) -> Option<i64> {
    if (b >= i64(0)) {
        if (a > { i64(9223372036854775807) - b }) { Option<i64>::None } else { Option<i64>::Some(a + b) }
    } else {
        if (a < { i64(-9223372036854775808) - b }) { Option<i64>::None } else { Option<i64>::Some(a + b) }
    }
}
