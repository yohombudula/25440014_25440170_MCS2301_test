# expect ast: (- (- (^ 2 (^ 3 2)) 4) (* 1 4))
# expect check: OK
# expect static: 504
# expect dynamic: 504
2 ^ 3 ^ 2 - 4 - 1 * 4
