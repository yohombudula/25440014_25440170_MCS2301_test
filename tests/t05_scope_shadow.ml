# expect ast: (let base 2 (fun grow n (neg (^ n base)) (let base 3 (call grow 2))))
# expect check: OK
# expect static: -4
# expect dynamic: -8
let base = 2 in
let fun grow(n) = -n ^ base in
let base = 3 in
grow(2)
