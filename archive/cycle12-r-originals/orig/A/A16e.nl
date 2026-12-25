export(c) fn wide_text(cstr text: Option<span<read,u16>>) -> bool { match text { None => { false }, Some(_) => { true }, } }
