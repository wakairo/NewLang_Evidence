struct Node { next: Option<ptr<Node>>, payload: u8, }
fn main()->unit {
    let tail=Node{next:Option<ptr<Node>>::None,payload:u8(2)};
    let tail_ptr=loan_read(tail){|r|ptr_from_ref(r)};
    let head=Node{next:Option<ptr<Node>>::None,payload:u8(1)};
    let old_none=loan_write(head@next){|w| replace(w,Option<ptr<Node>>::Some(tail_ptr)) };
    let observed=head@next;
    match observed {
        None=>{unit},
        Some(q)=>{let t2=Node{next:Option<ptr<Node>>::None,payload:u8(7)}; let tp=loan_read(t2){|r|ptr_from_ref(r)}; let o=loan_write(tail@next){|w|replace(w,Option<ptr<Node>>::Some(tp))}; unit},
    };
    let fresh=Node{next:Option<ptr<Node>>::None,payload:u8(8)};
    let j=tail@next;
    match j { None=>{unit}, Some(z)=>{ let y=loan_read_ptr(z){|r| ptr_from_ref(r)}; unit }, };
    unit
}
