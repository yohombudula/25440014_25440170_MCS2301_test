# expect ast: (if (<= 1 2) 3 true)
# expect check: TYPE ERROR: if branches have different types: int and bool
if 1 <= 2 then 3 else true
