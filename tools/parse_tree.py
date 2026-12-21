"""Helper: print the concrete parse tree of a MiniLang expression as nested
brackets, following the (left-recursive) rules of grammar.ebnf.

    python tools/parse_tree.py "2 ^ 3 ^ 2 - 4 - 1 * 4" "- 2 ^ 2 * 3"

The tree is rebuilt from the AST: each node knows which grammar level it
belongs to, and chain rules (Expr -> Or -> And -> ...) are added on the way
down. Parentheses are re-inserted where the grammar needs them.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mini.ast_nodes import BinOp, Bool, Call, Fun, If, Let, Neg, Not, Num, Var  # noqa: E402
from mini.parser import parse  # noqa: E402

LEVELS = ["Expr", "Or", "And", "Not", "Cmp", "Add", "Mul", "Unary", "Pow", "Prim"]
EXPR, OR, AND, NOT, CMP, ADD, MUL, UNARY, POW, PRIM = range(10)


def level_of(node) -> int:
    match node:
        case Let() | If() | Fun():
            return EXPR
        case BinOp("or"):
            return OR
        case BinOp("and"):
            return AND
        case Not():
            return NOT
        case BinOp("<" | "==" | "<=" | "!="):
            return CMP
        case BinOp("+" | "-"):
            return ADD
        case BinOp("*" | "/"):
            return MUL
        case Neg():
            return UNARY
        case BinOp("^"):
            return POW
    return PRIM


def tree(node, lvl: int) -> str:
    own = level_of(node)
    if own > lvl:                                   # chain rule, e.g. Add -> Mul
        return f"[{LEVELS[lvl]} {tree(node, lvl + 1)}]"
    if own < lvl:                                   # must have been in parentheses
        if lvl < PRIM:
            return f"[{LEVELS[lvl]} {tree(node, lvl + 1)}]"
        return f"[Prim '(' {tree(node, EXPR)} ')']"

    match node:
        case BinOp("or", l, r):
            return f"[Or {tree(l, OR)} 'or' {tree(r, AND)}]"
        case BinOp("and", l, r):
            return f"[And {tree(l, AND)} 'and' {tree(r, NOT)}]"
        case Not(e):
            return f"[Not 'not' {tree(e, NOT)}]"
        case BinOp("<" | "==" | "<=" | "!=" as op, l, r):
            return f"[Cmp {tree(l, ADD)} '{op}' {tree(r, ADD)}]"
        case BinOp("+" | "-" as op, l, r):
            return f"[Add {tree(l, ADD)} '{op}' {tree(r, MUL)}]"
        case BinOp("*" | "/" as op, l, r):
            return f"[Mul {tree(l, MUL)} '{op}' {tree(r, UNARY)}]"
        case BinOp("^", l, r):
            return f"[Pow {tree(l, PRIM)} '^' {tree(r, UNARY)}]"
        case Neg(e):
            return f"[Unary '-' {tree(e, UNARY)}]"
        case Num(v):
            return f"[Prim '{v}']"
        case Bool(v):
            return f"[Prim '{'true' if v else 'false'}']"
        case Var(name):
            return f"[Prim '{name}']"
        case Call(name, arg):
            return f"[Prim '{name}' '(' {tree(arg, EXPR)} ')']"
        case Let(name, value, body):
            return f"[Expr 'let' '{name}' '=' {tree(value, EXPR)} 'in' {tree(body, EXPR)}]"
        case Fun(name, param, fbody, body):
            return (f"[Expr 'let' 'fun' '{name}' '(' '{param}' ')' '=' "
                    f"{tree(fbody, EXPR)} 'in' {tree(body, EXPR)}]")
        case If(c, a, b):
            return f"[Expr 'if' {tree(c, EXPR)} 'then' {tree(a, EXPR)} 'else' {tree(b, EXPR)}]"
    raise ValueError(node)


if __name__ == "__main__":
    for sentence in sys.argv[1:]:
        print(tree(parse(sentence), EXPR))
