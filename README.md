# Python Code Quality Analyzer

Analyze Python syntax trees for long functions, argument counts, bare exception handlers and approximate cyclomatic complexity.

## Run

```sh
python app.py app.py --max-lines 25
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Static analysis

Parse Python source into an AST, walk function definitions and exception handlers, then emit line-numbered findings.

## Data contract and behavior

Each finding contains a rule ID, line number, and optional function name or measured value. Complexity is an approximate branch count.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Clean function, long function, excessive arguments and bare exception rules.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add configurable rule sets, project-wide reports and more precise complexity handling.
