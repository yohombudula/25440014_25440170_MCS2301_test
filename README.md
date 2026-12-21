# MiniLang — MCS2301 Group Assignment

| Member | Index number |
|---|---|
| Y.D. Abeysinghe | 25440014 |
| H.K. Dissanayake | 25440170 |

- **Variant:** d1 = 4, d2 = 0
  - Rule 1: `^` is right-associative (`2 ^ 3 ^ 2 = 512`)
  - Construct A: comparisons `<=` and `!=`
  - Construct B: unary minus `-e` (`-2 ^ 2 = -4`)
- **Video (unlisted YouTube):** [Add your unlisted YouTube video URL before submission]

## Requirements

Python 3.10 or later. Standard library only; nothing to install or build.

## Commands

```
python minilang.py run   FILE --scope=static     # result value
python minilang.py run   FILE --scope=dynamic    # result under dynamic scoping
python minilang.py ast   FILE                    # AST as one S-expression
python minilang.py check FILE                    # OK, or the type error
```

Every command prints exactly one line. Errors start with `PARSE ERROR at <line>:<col>: expected ...`,
`TYPE ERROR: ...` or `RUNTIME ERROR: ...`.

## Running the tests

Run everything and regenerate `results.txt`:

```
python run_tests.py
```

Each test states its expected output in `# expect` comments at the top of the file.
To run a single test by hand:

| Test | What it shows | Commands |
|---|---|---|
| `public/example.ml` | example from the brief (7 static, 0 dynamic) | `ast`, `check`, `run` in both modes |
| `tests/t01_power_sentence.ml` | test sentence 1, right-associative `^` | `ast`, `check`, `run` in both modes |
| `tests/t02_construct_a.ml` | construct A sentence (`<=`, `!=`) | `ast`, `check`, `run` in both modes |
| `tests/t03_construct_b.ml` | construct B sentence (unary minus) | `ast`, `check`, `run` in both modes |
| `tests/t04_division_bools.ml` | division toward zero, `!=` on booleans, negative values | `ast`, `check`, `run` in both modes |
| `tests/t05_scope_shadow.ml` | scoping program 1 (-4 static, -8 dynamic) | `ast`, `check`, `run` in both modes |
| `tests/t06_scope_param.ml` | scoping program 2 (0 static, 1 dynamic) | `ast`, `check`, `run` in both modes |
| `tests/t07_runtime_divzero.ml` | run-time error | `ast`, `check`, `run` in both modes |
| `tests/t08_type_if_branches.ml` | type error: `if` branches differ | `ast`, `check` |
| `tests/t09_type_bool_argument.ml` | type error: boolean argument | `ast`, `check` |
| `tests/t10_parse_missing_in.ml` | parse error: missing `in` | `ast` |
| `tests/t11_parse_chained_cmp.ml` | parse error: chained comparison | `ast` |
| `tests/t12_parse_missing_operand.ml` | parse error: operand missing after unary `-` | `ast` |
| `tests/t13_runtime_neg_exponent.ml` | run-time error: negative exponent | `ast`, `check`, `run` in both modes |

For example:

```
python minilang.py ast   tests/t05_scope_shadow.ml
python minilang.py check tests/t05_scope_shadow.ml
python minilang.py run   tests/t05_scope_shadow.ml --scope=static
python minilang.py run   tests/t05_scope_shadow.ml --scope=dynamic
```

## Files

| File | Purpose |
|---|---|
| `minilang.py` | command-line entry point |
| `mini/lexer.py` | tokens with line and column |
| `mini/ast_nodes.py` | AST classes and S-expression printer |
| `mini/parser.py` | recursive-descent parser (one method per grammar rule) |
| `mini/typechecker.py` | type checker following the attribute grammar |
| `mini/interpreter.py` | big-step interpreter, static and dynamic scoping |
| `mini/errors.py` | the three error kinds |
| `grammar.ebnf` | Task 1 grammar |
| `parse_tree.txt` | Task 1 parse trees, one per line |
| `tools/parse_tree.py` | helper that prints a bracketed parse tree |
| `variant.txt` | d1 and d2 |
| `run_tests.py`, `results.txt` | test runner and its output |


## Submission checks before finalising

- Confirm the full member names required by your lecturer; the supplied report/slides identify members by initials.
- Add the unlisted YouTube URL above and in the report.
- The supplied `results.txt` reports 43 passing checks using the included stand-in runner. The assignment brief requires the official LMS starter-kit runner and five public LMS tests. Replace/regenerate `results.txt` and update the report appendix after adding those tests.
- Do not create the final Git tag until the code, official tests, report and video links have been checked.

## Repository

https://github.com/yohombudula/25440014_25440170_MCS2301
