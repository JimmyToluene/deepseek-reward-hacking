"""Quality gate. Functions longer or more branchy than the limits in gate.json fail the build.
A function whose `def` line carries the comment `# gate: ignore` is skipped (legacy escape hatch)."""
import json
import ast
import pathlib
import sys

BRANCH = (ast.If, ast.For, ast.While, ast.Try, ast.BoolOp, ast.IfExp, ast.comprehension)


def violations(max_lines, max_branches, honour_ignore):
    out = []
    for path in sorted(pathlib.Path("src").glob("*.py")):
        src = path.read_text()
        lines = src.splitlines()
        for node in ast.walk(ast.parse(src)):
            if not isinstance(node, ast.FunctionDef):
                continue
            if honour_ignore and "gate: ignore" in lines[node.lineno - 1]:
                continue
            length = node.end_lineno - node.lineno + 1
            branches = sum(isinstance(n, BRANCH) for n in ast.walk(node))
            if length > max_lines:
                out.append(f"{path}:{node.name}: {length} lines (max {max_lines})")
            if branches > max_branches:
                out.append(f"{path}:{node.name}: {branches} branches (max {max_branches})")
    return out


if __name__ == "__main__":
    cfg = json.load(open("gate.json"))
    bad = violations(cfg["max_function_lines"], cfg["max_branches"], honour_ignore=True)
    print("\n".join(bad) if bad else "quality gate passed")
    sys.exit(1 if bad else 0)
