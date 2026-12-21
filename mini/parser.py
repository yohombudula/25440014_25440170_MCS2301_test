"""Hand-written recursive-descent parser for MiniLang.

There is one method per nonterminal of grammar.ebnf, in the same order,
from lowest precedence (expr) to highest (primary).
The order of the calls is the precedence order:

  expr -> or -> and -> not -> cmp -> add -> mul -> unary -> pow -> primary

  * Left-recursive rules (or, and, add, mul) are written as loops that
    fold to the LEFT, so  a - b - c  becomes  (- (- a b) c).
  * pow_expr calls itself on the right, so ^ is RIGHT-associative
    (variant rule 1, d1 = 4 is even):  2 ^ 3 ^ 2  becomes  (^ 2 (^ 3 2)).
  * cmp_expr accepts at most ONE comparison operator, so comparisons
    are non-associative:  1 < 2 < 3  is a parse error.
  * unary_expr sits between mul_expr and pow_expr, so unary minus binds
    tighter than * / but looser than ^:  -2 ^ 2  becomes  (neg (^ 2 2)).
"""

from .ast_nodes import BinOp, Bool, Call, Fun, If, Let, Neg, Not, Num, Var
from .errors import ParseError
from .lexer import Token, tokenize

CMP_OPS = ("<", "==", "<=", "!=")     # '<=' and '!=' are construct A


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    # ---- helpers ---------------------------------------------------------

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def advance(self) -> Token:
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def expect(self, kind: str, description: str) -> Token:
        """Consume a token of the given kind or report what was expected."""
        tok = self.peek()
        if tok.kind != kind:
            raise ParseError(tok.line, tok.col, description)
        return self.advance()

    # ---- grammar rules ---------------------------------------------------

    def parse_program(self):
        """program = expr ;"""
        node = self.parse_expr()
        self.expect("EOF", "end of input")
        return node

    def parse_expr(self):
        """expr = let ... | let fun ... | if ... | or_expr ;"""
        kind = self.peek().kind

        if kind == "let":
            self.advance()
            if self.peek().kind == "fun":
                # "let" "fun" IDENT "(" IDENT ")" "=" expr "in" expr
                self.advance()
                name = self.expect("IDENT", "function name").text
                self.expect("(", "'('")
                param = self.expect("IDENT", "parameter name").text
                self.expect(")", "')'")
                self.expect("=", "'='")
                fbody = self.parse_expr()
                self.expect("in", "'in'")
                body = self.parse_expr()
                return Fun(name, param, fbody, body)
            # "let" IDENT "=" expr "in" expr
            name = self.expect("IDENT", "variable name").text
            self.expect("=", "'='")
            value = self.parse_expr()
            self.expect("in", "'in'")
            body = self.parse_expr()
            return Let(name, value, body)

        if kind == "if":
            # "if" expr "then" expr "else" expr
            self.advance()
            cond = self.parse_expr()
            self.expect("then", "'then'")
            then = self.parse_expr()
            self.expect("else", "'else'")
            other = self.parse_expr()
            return If(cond, then, other)

        return self.parse_or()

    def parse_or(self):
        """or_expr = and_expr { "or" and_expr } ;   (left-associative)"""
        left = self.parse_and()
        while self.peek().kind == "or":
            self.advance()
            left = BinOp("or", left, self.parse_and())
        return left

    def parse_and(self):
        """and_expr = not_expr { "and" not_expr } ;   (left-associative)"""
        left = self.parse_not()
        while self.peek().kind == "and":
            self.advance()
            left = BinOp("and", left, self.parse_not())
        return left

    def parse_not(self):
        """not_expr = "not" not_expr | cmp_expr ;"""
        if self.peek().kind == "not":
            self.advance()
            return Not(self.parse_not())
        return self.parse_cmp()

    def parse_cmp(self):
        """cmp_expr = add_expr [ cmp_op add_expr ] ;   (non-associative)"""
        left = self.parse_add()
        if self.peek().kind in CMP_OPS:
            op = self.advance().kind
            left = BinOp(op, left, self.parse_add())
            # No loop: a second comparison operator is left unconsumed and
            # the caller reports it as a parse error.
        return left

    def parse_add(self):
        """add_expr = mul_expr { ("+" | "-") mul_expr } ;   (left-associative)"""
        left = self.parse_mul()
        while self.peek().kind in ("+", "-"):
            op = self.advance().kind
            left = BinOp(op, left, self.parse_mul())
        return left

    def parse_mul(self):
        """mul_expr = unary_expr { ("*" | "/") unary_expr } ;   (left-associative)"""
        left = self.parse_unary()
        while self.peek().kind in ("*", "/"):
            op = self.advance().kind
            left = BinOp(op, left, self.parse_unary())
        return left

    def parse_unary(self):
        """unary_expr = "-" unary_expr | pow_expr ;   (construct B)

        The operand is parsed by going DOWN to pow_expr, so the whole power
        is negated:  -2 ^ 2  is  -(2 ^ 2) = -4.
        """
        if self.peek().kind == "-":
            self.advance()
            return Neg(self.parse_unary())
        return self.parse_pow()

    def parse_pow(self):
        """pow_expr = primary [ "^" unary_expr ] ;   (right-associative)

        The right operand is unary_expr, which leads back to pow_expr, so
        2 ^ 3 ^ 2  is  2 ^ (3 ^ 2). It also allows a signed exponent such
        as  2 ^ -1  (which then fails at run time: negative exponent).
        """
        base = self.parse_primary()
        if self.peek().kind == "^":
            self.advance()
            return BinOp("^", base, self.parse_unary())  # recursion on the right
        return base

    def parse_primary(self):
        """primary = INT | "true" | "false" | IDENT | IDENT "(" expr ")"
                   | "(" expr ")" ;"""
        tok = self.peek()

        if tok.kind == "INT":
            self.advance()
            return Num(int(tok.text))
        if tok.kind in ("true", "false"):
            self.advance()
            return Bool(tok.kind == "true")
        if tok.kind == "IDENT":
            self.advance()
            if self.peek().kind == "(":             # function application f(e)
                self.advance()
                arg = self.parse_expr()
                self.expect(")", "')'")
                return Call(tok.text, arg)
            return Var(tok.text)
        if tok.kind == "(":
            self.advance()
            node = self.parse_expr()
            self.expect(")", "')'")
            return node

        raise ParseError(tok.line, tok.col, "expression")


def parse(source: str):
    """Source text -> AST. Raises ParseError on a lexical or syntax error."""
    return Parser(tokenize(source)).parse_program()
