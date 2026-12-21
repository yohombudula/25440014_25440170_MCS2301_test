# expect ast: (and (<= (+ 1 2) 3) (!= 4 5))
# expect check: OK
# expect static: true
# expect dynamic: true
1 + 2 <= 3 and 4 != 5
