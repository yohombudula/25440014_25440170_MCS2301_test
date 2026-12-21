# expect ast: (fun inc x (+ x 1) (call inc (!= 4 5)))
# expect check: TYPE ERROR: argument of function 'inc' must be int, got bool
let fun inc(x) = x + 1 in
inc(4 != 5)
