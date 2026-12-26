"""AST control-flow complexity and function-level risk ranking."""

import ast

BRANCHES = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp, ast.Match)
def function_metrics(node):
    branches = 1
    returns = 0
    calls = set()
    for child in ast.walk(node):
        if isinstance(child, BRANCHES):
            branches += 1
        elif isinstance(child, ast.BoolOp):
            branches += len(child.values) - 1
        elif isinstance(child, ast.Return):
            returns += 1
        elif isinstance(child, ast.Call) and isinstance(child.func, ast.Name):
            calls.add(child.func.id)
    return {"function": node.name, "cyclomatic": branches, "returns": returns,
            "loc": node.end_lineno - node.lineno + 1, "calls": sorted(calls)}

def analyze(data):
    functions, syntax_errors = [], []
    for name, source in sorted(data["sources"].items()):
        try:
            tree = ast.parse(source)
        except SyntaxError as exc:
            syntax_errors.append({"file": name, "line": exc.lineno})
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.append({"file": name, **function_metrics(node)})
    functions.sort(key=lambda row: (-row["cyclomatic"], -row["loc"], row["file"]))
    return {"functions": functions, "syntax_errors": syntax_errors,
            "over_budget": sum(f["cyclomatic"] > data["max_lines"] for f in functions)}
