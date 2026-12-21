# expect ast: (let n 100 (fun addn k (+ k n) (fun twice n (+ (call addn n) (call addn n)) (if (<= (call twice 5) 50) 1 0))))
# expect check: OK
# expect static: 0
# expect dynamic: 1
let n = 100 in
let fun addn(k) = k + n in
let fun twice(n) = addn(n) + addn(n) in
if twice(5) <= 50 then 1 else 0
