// 代役：Task（中を見ないCの型 SortSubtask）、now_ms（薄いC。pTask->pSorter->db->pVfs をたどる）、say（薄いC。fprintf）
struct Task { t: i64 }
fn now_ms(task: ref<read,Task>) -> i64 { read(task@t) }
fn say(t: i64, event: span<read,u8>) -> unit { unit }
fn block_debug(task: ref<read,Task>, blocked: i32, event: span<read,u8>) -> unit {
    if (blocked != i32(0)) { say(now_ms(task), event) } else { unit }
}
fn main() -> unit { let k = Task { t: i64(5) }; let e = Array<u8,2>{u8(104), u8(105)}; loan_read(k) { |a| loan_read(e) { |b| block_debug(a, i32(1), array_span(b)) } }; unit }
