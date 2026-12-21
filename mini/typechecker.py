"""Static type checker. Follows the attribute grammar in report Appendix A.

  * The INHERITED attribute `env` is the `env` parameter: it is passed
    DOWN from a node to its children (name -> type).
  * The SYNTHESISED attribute `type` is the return value: it is computed
    from the children's types and passed UP.

Types are 'int', 'bool' and 'fun' (the only function type, int -> int).
"""

from .ast_nodes import BinOp, Bool, Call, Fun, If, Let, Neg, Not, Num, Var
from .errors import TypeCheckError

INT, BOOL, FUN = "int", "bool", "fun"

ARITH_OPS = ("+", "-", "*", "/", "^")      # int x int -> int
INT_CMP_OPS = ("<", "==", "<=")            # int x int -> bool
BOOL_OPS = ("and", "or")                   # bool x bool -> bool


def check(node, env: dict[str, str]) -> str:
    """Return the type of `node` in environment `env`, or raise TypeCheckError."""
    match node:
        case Num():
            return INT

        case Bool():
            return BOOL

        case Var(name):
            if name not in env:
                raise TypeCheckError(f"undeclared variable '{name}'")
            if env[name] == FUN:
                raise TypeCheckError(f"'{name}' is a function and must be called with an argument")
            return env[name]

        case BinOp(op, left, right):
            lt = check(left, env)
            rt = check(right, env)
            if op in ARITH_OPS:
                if (lt, rt) != (INT, INT):
                    raise TypeCheckError(f"operator '{op}' expects int operands, got {lt} and {rt}")
                return INT
            if op in INT_CMP_OPS:
                if (lt, rt) != (INT, INT):
                    raise TypeCheckError(f"operator '{op}' expects int operands, got {lt} and {rt}")
                return BOOL
            if op == "!=":                 # construct A: two ints or two bools
                if lt != rt:
                    raise TypeCheckError(f"operator '!=' expects two ints or two bools, got {lt} and {rt}")
                return BOOL
            if op in BOOL_OPS:
                if (lt, rt) != (BOOL, BOOL):
                    raise TypeCheckError(f"operator '{op}' expects bool operands, got {lt} and {rt}")
                return BOOL
            raise TypeCheckError(f"unknown operator '{op}'")

        case Not(operand):
            t = check(operand, env)
            if t != BOOL:
                raise TypeCheckError(f"'not' expects a bool operand, got {t}")
            return BOOL

        case Let(name, value, body):
            vt = check(value, env)                      # x is NOT visible in e1
            return check(body, {**env, name: vt})       # x is visible only in e2

        case If(cond, then, other):
            ct = check(cond, env)
            if ct != BOOL:
                raise TypeCheckError(f"if condition must be bool, got {ct}")
            tt = check(then, env)
            et = check(other, env)
            if tt != et:
                raise TypeCheckError(f"if branches have different types: {tt} and {et}")
            return tt

        case Fun(name, param, fbody, body):
            # The body sees the parameter as int but NOT the function itself
            # (functions are not recursive).
            bt = check(fbody, {**env, param: INT})
            if bt != INT:
                raise TypeCheckError(f"body of function '{name}' must be int, got {bt}")
            return check(body, {**env, name: FUN})

        case Call(name, arg):
            if name not in env:
                raise TypeCheckError(f"undeclared function '{name}'")
            if env[name] != FUN:
                raise TypeCheckError(f"'{name}' is not a function")
            at = check(arg, env)
            if at != INT:
                raise TypeCheckError(f"argument of function '{name}' must be int, got {at}")
            return INT

        case Neg(operand):                              # construct B: int -> int
            t = check(operand, env)
            if t != INT:
                raise TypeCheckError(f"unary '-' expects an int operand, got {t}")
            return INT

    raise TypeCheckError(f"unknown AST node {node!r}")


def check_program(ast) -> str:
    """Type-check a whole program, starting from the empty environment."""
    return check(ast, {})
