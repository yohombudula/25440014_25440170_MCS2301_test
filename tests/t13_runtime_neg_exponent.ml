# expect ast: (let e 1 (^ 2 (neg e)))
# expect check: OK
# expect static: RUNTIME ERROR: negative exponent
# expect dynamic: RUNTIME ERROR: negative exponent
let e = 1 in
2 ^ -e
