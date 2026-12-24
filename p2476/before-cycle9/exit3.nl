struct Zed{next:Option<ptr<Zed>>,payload:u8}
fn zed()->unit{let zt=Zed{next:Option<ptr<Zed>>::None,payload:u8(2)};let zp=loan_read(zt){|r|ptr_from_ref(r)};let zh=Zed{next:Option<ptr<Zed>>::None,payload:u8(1)};zh@payload;unit}
fn main()->unit{ zed();let x=u8(7);let p=loan_read(x){|r|let y=u8(9);let q=loan_read(y){|s|ptr_from_ref(s)};q};unit}
