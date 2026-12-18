fn main()->unit{let missing=Option<u32>::None; let actual=match missing { None=>{u32(41)}, Some(value)=>{value}, }; assert(actual==u32(41)); unit}
