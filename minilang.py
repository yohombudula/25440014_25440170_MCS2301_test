"""MiniLang command-line entry point (Python 3.10+, standard library only).

    python minilang.py run   FILE --scope=static     result value
    python minilang.py run   FILE --scope=dynamic    result under dynamic scoping
    python minilang.py ast   FILE                    AST as one S-expression
    python minilang.py check FILE                    OK, or the type error

Every command prints exactly one line. Errors start with PARSE ERROR,
TYPE ERROR or RUNTIME ERROR and the process exits with status 1.
"""

import sys

from mini.ast_nodes import to_sexpr
from mini.errors import MiniLangError
from mini.interpreter import run_program
from mini.parser import parse
from mini.typechecker import check_program

USAGE = "usage: python minilang.py (run FILE [--scope=static|dynamic] | ast FILE | check FILE)"


def main(argv: list[str]) -> int:
    scope = "static"
    positional = []
    for arg in argv:
        if arg.startswith("--scope="):
            scope = arg.split("=", 1)[1]
        else:
            positional.append(arg)

    if (len(positional) != 2
            or positional[0] not in ("run", "ast", "check")
            or scope not in ("static", "dynamic")):
        print(USAGE, file=sys.stderr)
        return 2

    command, path = positional
    try:
        with open(path, encoding="utf-8") as f:
            source = f.read()
    except OSError as err:
        print(f"cannot read {path}: {err.strerror}", file=sys.stderr)
        return 2

    try:
        ast = parse(source)                 # every command parses first
        if command == "ast":
            print(to_sexpr(ast))
        elif command == "check":
            check_program(ast)
            print("OK")
        else:                               # run: type-check, then evaluate
            check_program(ast)
            print(run_program(ast, scope))
    except MiniLangError as err:
        print(err)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
