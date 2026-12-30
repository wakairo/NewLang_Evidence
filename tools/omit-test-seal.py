"""Test-only control: omit one seal at grant-result entry sites on a private compiler copy."""
from pathlib import Path
import sys

source=Path(sys.argv[1])/'src'/'semantic_check.c'
text=source.read_text()
marker='''    if (!body.symbolic_domains && !body.symbolic_owner_values &&
        (predicate_result || widening_result || scalar_unit_result ||
         scalar_h_read || current_result || result_world || ordinary_control ||
         quantity_result || nominal_result || five_tail_writer ||
         array_update_result || grant_result) &&
'''
assert text.count(marker)==1
replacement=marker+'''        !grant_result &&
'''
source.write_text(text.replace(marker,replacement))
