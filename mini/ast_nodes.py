"""AST node classes and the S-expression printer used by the `ast` command."""

from dataclasses import dataclass


@dataclass
class Num:
    value: int


@dataclass
class Bool:
    value: bool


@dataclass
class Var:
    name: str


@dataclass
class BinOp:
    """Every binary operator: + - * / ^ < == <= != and or."""
    op: str
    left: object
    right: object


@dataclass
class Not:
    operand: object


@dataclass
class Let:
    """let name = value in body"""
    name: str
    value: object
    body: object


@dataclass
class If:
    cond: object
    then: object
    other: object


@dataclass
class Fun:
    """let fun name(param) = fbody in body"""
    name: str
    param: str
    fbody: object
    body: object


@dataclass
class Call:
    """name(arg)"""
    name: str
    arg: object


@dataclass
class Neg:
    """Unary minus  -operand  (construct B)."""
    operand: object


def to_sexpr(node) -> str:
    """Print the AST as one S-expression on one line."""
    match node:
        case Num(value):
            return str(value)
        case Bool(value):
            return "true" if value else "false"
        case Var(name):
            return name
        case BinOp(op, left, right):
            return f"({op} {to_sexpr(left)} {to_sexpr(right)})"
        case Not(operand):
            return f"(not {to_sexpr(operand)})"
        case Let(name, value, body):
            return f"(let {name} {to_sexpr(value)} {to_sexpr(body)})"
        case If(cond, then, other):
            return f"(if {to_sexpr(cond)} {to_sexpr(then)} {to_sexpr(other)})"
        case Fun(name, param, fbody, body):
            return f"(fun {name} {param} {to_sexpr(fbody)} {to_sexpr(body)})"
        case Call(name, arg):
            return f"(call {name} {to_sexpr(arg)})"
        case Neg(operand):
            return f"(neg {to_sexpr(operand)})"
    raise ValueError(f"unknown AST node: {node!r}")
