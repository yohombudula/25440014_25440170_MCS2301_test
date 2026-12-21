"""The three kinds of error MiniLang can report.

Each one prints as exactly one line with the prefix required by the brief.
"""


class MiniLangError(Exception):
    """Base class so the command line can catch all three in one place."""


class ParseError(MiniLangError):
    def __init__(self, line: int, col: int, expected: str):
        self.line, self.col, self.expected = line, col, expected
        super().__init__(f"PARSE ERROR at {line}:{col}: expected {expected}")


class TypeCheckError(MiniLangError):
    def __init__(self, message: str):
        super().__init__(f"TYPE ERROR: {message}")


class RunTimeError(MiniLangError):
    def __init__(self, message: str):
        super().__init__(f"RUNTIME ERROR: {message}")
