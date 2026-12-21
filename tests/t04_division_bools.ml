# expect ast: (let neg (neg 7) (let ok (== (/ neg 2) (neg 3)) (if (and (!= ok false) (not (<= neg (neg 8)))) (- (/ neg 2) (neg 1)) 0)))
# expect check: OK
# expect static: -2
# expect dynamic: -2
let neg = -7 in
let ok = neg / 2 == -3 in
if ok != false and not (neg <= -8)
then neg / 2 - - 1
else 0
