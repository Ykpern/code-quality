import argparse
import ast
import json
from pathlib import Path

BRANCH = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp)

def analyze(source, max_lines=40):
    tree = ast.parse(source)
    issues = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            lines = (node.end_lineno or node.lineno) - node.lineno + 1
            complexity = 1 + sum(isinstance(n, BRANCH) for n in ast.walk(node))
            arguments = len(node.args.args) + len(node.args.kwonlyargs) + len(node.args.posonlyargs)
            for condition, kind, value in [(lines > max_lines, "long_function", lines),
                                            (complexity > 8, "complexity", complexity),
                                            (arguments > 5, "too_many_arguments", arguments)]:
                if condition:
                    issues.append({"line": node.lineno, "function": node.name, "rule": kind, "value": value})
        elif isinstance(node, ast.ExceptHandler) and node.type is None:
            issues.append({"line": node.lineno, "rule": "bare_except"})
    return sorted(issues, key=lambda x: x["line"])

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--max-lines", type=int, default=40)
    a = p.parse_args()
    print(json.dumps(analyze(a.path.read_text(encoding="utf-8"), a.max_lines), indent=2))
