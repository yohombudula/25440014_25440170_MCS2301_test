"""Big-step interpreter. Follows the operational semantics in report Appendix B.

evaluate(node, env, scope) returns the value of `node`, where `env` maps
names to values and `scope` is 'static' or 'dynamic'.

The ONLY place the two scoping modes differ is the Call case:
  * static  -- the body runs in the environment saved when the function
               was DEFINED (the closure environment);
  * dynamic -- the body runs in the environment of the CALLER.
"""

from dataclasses import dataclass

from .ast_nodes import BinOp, Bool, Call, Fun, If, Let, Neg, Not, Num, Var
from .errors import RunTimeError


@dataclass
class Closure:
    """A function value: parameter, body, and the definition environment."""
    param: str
    body: object
    env: dict


def need_int(value, what: str) -> int:
    # type(...) is used because in Python bool is a subclass of int.
    if type(value) is not int:
        raise RunTimeError(f"{what} must be an integer")
    return value


def need_bool(value, what: str) -> bool:
    if type(value) is not bool:
        raise RunTimeError(f"{what} must be a boolean")
    return value


def int_div(a: int, b: int) -> int:
    """Integer division rounding toward zero: (0 - 7) / 2 = -3.

    Python's // rounds down (-7 // 2 == -4), so divide the absolute
    values and put the sign back afterwards.
    """
    if b == 0:
        raise RunTimeError("division by zero")
    quotient = abs(a) // abs(b)
    return quotient if (a < 0) == (b < 0) else -quotient


def int_pow(a: int, b: int) -> int:
    if b < 0:
        raise RunTimeError("negative exponent")
    return a ** b


def evaluate(node, env: dict, scope: str):
    match node:
        case Num(value):
            return value

        case Bool(value):
            return value

        case Var(name):
            if name not in env:
                raise RunTimeError(f"undefined variable '{name}'")
            value = env[name]
            if isinstance(value, Closure):
                raise RunTimeError(f"'{name}' is a function, not a value")
            return value

        case BinOp("and", left, right):
            # Both operands are always evaluated (no short-circuit).
            lv = need_bool(evaluate(left, env, scope), "operand of 'and'")
            rv = need_bool(evaluate(right, env, scope), "operand of 'and'")
            return lv and rv

        case BinOp("or", left, right):
            lv = need_bool(evaluate(left, env, scope), "operand of 'or'")
            rv = need_bool(evaluate(right, env, scope), "operand of 'or'")
            return lv or rv

        case BinOp("!=", left, right):             # construct A
            lv = evaluate(left, env, scope)
            rv = evaluate(right, env, scope)
            if type(lv) is not type(rv):
                raise RunTimeError("operands of '!=' must have the same type")
            return lv != rv

        case BinOp(op, left, right):
            lv = need_int(evaluate(left, env, scope), f"operand of '{op}'")
            rv = need_int(evaluate(right, env, scope), f"operand of '{op}'")
            match op:
                case "+":
                    return lv + rv
                case "-":
                    return lv - rv
                case "*":
                    return lv * rv
                case "/":
                    return int_div(lv, rv)
                case "^":
                    return int_pow(lv, rv)
                case "<":
                    return lv < rv
                case "==":
                    return lv == rv
                case "<=":                         # construct A
                    return lv <= rv
            raise RunTimeError(f"unknown operator '{op}'")

        case Not(operand):
            return not need_bool(evaluate(operand, env, scope), "operand of 'not'")

        case Let(name, value, body):
            v1 = evaluate(value, env, scope)
            return evaluate(body, {**env, name: v1}, scope)

        case If(cond, then, other):
            # Only the chosen branch is evaluated.
            if need_bool(evaluate(cond, env, scope), "if condition"):
                return evaluate(then, env, scope)
            return evaluate(other, env, scope)

        case Fun(name, param, fbody, body):
            closure = Closure(param, fbody, env)   # remember the definition env
            return evaluate(body, {**env, name: closure}, scope)

        case Call(name, arg):
            if name not in env:
                raise RunTimeError(f"undefined function '{name}'")
            closure = env[name]
            if not isinstance(closure, Closure):
                raise RunTimeError(f"'{name}' is not a function")
            argument = need_int(evaluate(arg, env, scope), f"argument of '{name}'")

            if scope == "static":
                base_env = closure.env             # where the function was defined
            else:
                base_env = env                     # where the function is called

            result = evaluate(closure.body, {**base_env, closure.param: argument}, scope)
            return need_int(result, f"result of '{name}'")

        case Neg(operand):                         # construct B
            return -need_int(evaluate(operand, env, scope), "operand of unary '-'")

    raise RunTimeError(f"unknown AST node {node!r}")


def show(value) -> str:
    """Print a result value the MiniLang way: 7, true, false."""
    if type(value) is bool:
        return "true" if value else "false"
    return str(value)


def run_program(ast, scope: str) -> str:
    return show(evaluate(ast, {}, scope))
