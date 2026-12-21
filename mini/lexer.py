"""Lexer: turns MiniLang source text into a list of tokens.

Every token remembers its line and column (both starting at 1) so the
parser can report `PARSE ERROR at <line>:<col>`.
"""

from dataclasses import dataclass

from .errors import ParseError

KEYWORDS = {
    "let", "fun", "in", "if", "then", "else",
    "and", "or", "not", "true", "false",
}

# Two-character symbols are listed first so '<=' is not read as '<' then '='.
# '<=' and '!=' are construct A (digit 4). Unary minus (construct B, digit 0)
# reuses the '-' symbol; the parser decides whether a '-' is unary or binary.
SYMBOLS = ["==", "<=", "!=", "+", "-", "*", "/", "^", "<", "=", "(", ")", ","]


@dataclass
class Token:
    kind: str   # 'INT', 'IDENT', 'EOF', or the keyword / symbol itself
    text: str
    line: int
    col: int


def tokenize(source: str) -> list[Token]:
    tokens: list[Token] = []
    i, line, col = 0, 1, 1
    n = len(source)

    while i < n:
        ch = source[i]

        if ch == "\n":
            i, line, col = i + 1, line + 1, 1
        elif ch in " \t\r":
            i, col = i + 1, col + 1
        elif ch == "#":                       # comment: skip to end of line
            while i < n and source[i] != "\n":
                i += 1
        elif ch.isascii() and ch.isdigit():   # integer literal
            start = i
            while i < n and source[i].isascii() and source[i].isdigit():
                i += 1
            tokens.append(Token("INT", source[start:i], line, col))
            col += i - start
        elif ch.isascii() and ch.isalpha():   # identifier or keyword
            start = i
            while i < n and source[i].isascii() and (source[i].isalnum() or source[i] == "_"):
                i += 1
            word = source[start:i]
            kind = word if word in KEYWORDS else "IDENT"
            tokens.append(Token(kind, word, line, col))
            col += i - start
        else:                                 # operator or punctuation
            for sym in SYMBOLS:
                if source.startswith(sym, i):
                    tokens.append(Token(sym, sym, line, col))
                    i, col = i + len(sym), col + len(sym)
                    break
            else:
                raise ParseError(line, col, "a valid MiniLang symbol")

    tokens.append(Token("EOF", "", line, col))
    return tokens
