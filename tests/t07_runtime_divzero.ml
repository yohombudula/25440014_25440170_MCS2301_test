# expect ast: (let d (- 3 3) (/ 10 d))
# expect check: OK
# expect static: RUNTIME ERROR: division by zero
# expect dynamic: RUNTIME ERROR: division by zero
let d = 3 - 3 in
10 / d
